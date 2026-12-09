# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""check in a product repository: gates 1 to 7, the report, the ledger, and sync."""

import json
import os
import shutil
import subprocess
import unittest

from helpers import BEHAVIOUR, COMMIT, GLOSSARY, TempDirTest, run, write


def gates(data):
    return sorted(e.get("gate", "") for e in data["errors"])


def kinds(data):
    return sorted(r["kind"] for r in data["report"])


class Sync(TempDirTest):
    def test_sync_copies_bytes_and_writes_lock(self):
        spec = self.built_spec()
        product = self.make_product(spec)
        with open(os.path.join(spec, "index.json"), "rb") as a, open(os.path.join(product, ".spec/index.json"), "rb") as b:
            self.assertEqual(a.read(), b.read())
        lock = json.load(open(os.path.join(product, ".spec/lock.json")))
        self.assertEqual(sorted(lock), ["commit", "date", "sha256"])
        self.assertEqual(lock["commit"], COMMIT)
        self.assertRegex(lock["date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertRegex(lock["sha256"], r"^[0-9a-f]{64}$")

    def test_sync_refuses_short_sha_and_bad_index(self):
        spec = self.built_spec()
        product = os.path.join(self.tmp, "p")
        os.makedirs(product)
        code, out = run(["sync", os.path.join(spec, "index.json"), "--commit", "abc123"], product)
        self.assertEqual(code, 2)
        self.assertIn("is not a full lowercase commit SHA", out)
        write(product, "bad.json", '{"format": 99}')
        code, out = run(["sync", "bad.json", "--commit", COMMIT], product)
        self.assertEqual(code, 2)
        self.assertIn("index format 99", out)
        self.assertFalse(os.path.exists(os.path.join(product, ".spec")))

    def test_sync_refused_in_spec_repository(self):
        spec = self.built_spec()
        code, out = run(["sync", "index.json", "--commit", COMMIT], spec)
        self.assertEqual(code, 2)


class Lock(TempDirTest):
    def test_gate_1_hash_mismatch(self):
        product = self.make_product(self.built_spec())
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        path = os.path.join(product, ".spec/index.json")
        with open(path, "a", encoding="utf-8") as f:
            f.write(" ")
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["1"])
        self.assertIn("does not match the hash", data["errors"][0]["message"])

    def test_missing_lock_is_exit_2(self):
        product = self.make_product(self.built_spec())
        os.remove(os.path.join(product, ".spec/lock.json"))
        code, data = self.check_json(product)
        self.assertEqual(code, 2)


class Markers(TempDirTest):
    def product(self, text):
        spec = self.built_spec()
        return self.make_product(spec, files={"src/main.rs": text})

    def errors_for(self, text):
        product = self.product(text)
        code, data = self.check_json(product)
        return code, data

    def test_good_markers(self):
        code, data = self.errors_for(
            "// spec[impl session.fuel.stop+2]\n// spec[verify session.fuel.stop+2] and spec[ref routing.plan.store]\n")
        self.assertEqual(code, 0, data)

    def test_unknown_id(self):
        code, data = self.errors_for("// spec[impl session.fuel.halt]\n")
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["2"])
        e = data["errors"][0]
        self.assertEqual((e["file"], e["line"]), ("src/main.rs", 1))
        self.assertIn("not in the pinned spec", e["message"])

    def test_retired_id(self):
        code, data = self.errors_for("\n// spec[verify routing.old.rule]\n")
        e = data["errors"][0]
        self.assertEqual((e["gate"], e["line"]), ("2", 2))
        self.assertIn("retired statement routing.old.rule", e["message"])
        self.assertIn("spec[verify routing.plan.store]", e["fix"])

    def test_renamed_id_names_the_new_id(self):
        code, data = self.errors_for("// spec[impl session.budget.stop]\n")
        e = data["errors"][0]
        self.assertEqual(e["gate"], "2")
        self.assertIn("renamed to session.fuel.stop", e["message"])
        self.assertIn("spec[impl session.fuel.stop+2]", e["fix"])

    def test_stale_version(self):
        code, data = self.errors_for("// spec[impl session.fuel.stop]\n")
        e = data["errors"][0]
        self.assertEqual(e["gate"], "3")
        self.assertIn("cites version 1 of session.fuel.stop; the pinned spec holds version 2", e["message"])
        self.assertIn("vapor-spec show session.fuel.stop", e["fix"])

    def test_future_version(self):
        code, data = self.errors_for("// spec[impl session.fuel.stop+5]\n")
        self.assertEqual(gates(data), ["2"])

    def test_malformed_marker(self):
        code, data = self.errors_for("// spec[impl Session.Fuel]\n// spec[impl session.fuel.stop+1]\n")
        self.assertEqual(gates(data), ["2", "2"])

    def test_code_that_is_not_a_marker(self):
        code, data = self.errors_for('let a = spec[key]; let b = spec["impl x"]; let c = myspec[impl nothing.here];\n')
        self.assertEqual(code, 0, data)

    def test_impl_on_proposed_is_reported(self):
        code, data = self.errors_for("// spec[impl routing.plan.store]\n")
        self.assertEqual(code, 0)
        self.assertIn("impl-on-proposed", kinds(data))

    def test_markers_in_spec_dir_are_ignored(self):
        product = self.product("")
        write(product, ".spec/notes.md", "spec[impl nothing.here]\n")
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)


class Ledger(TempDirTest):
    def product(self, text):
        return self.make_product(self.built_spec(), files={"src/lib.rs": text})

    def ledger(self, product):
        return json.load(open(os.path.join(product, ".spec/ledger.json")))

    def test_init_records_counts(self):
        product = self.product("struct AccountRecord { account_id: u32 }\n// tasks: run the task\n")
        self.assertEqual(self.ledger(product)["names"], {"account": 2, "task": 2})

    def test_rise_fails_fall_passes_tighten(self):
        product = self.product("struct AccountRecord { account_id: u32 }\n")
        write(product, "src/lib.rs", "struct AccountRecord { account_id: u32, accounts: Vec<u8> }\n")
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["4"])
        e = data["errors"][0]
        self.assertEqual(e["file"], ".spec/ledger.json")
        self.assertIn('retired name "account": 3 occurrences, the ledger allows 2', e["message"])
        write(product, "src/lib.rs", "struct HarnessRecord { account_id: u32 }\n")
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        self.assertIn("below-ledger", kinds(data))
        code, out = run(["ledger", "--tighten"], product)
        self.assertEqual(code, 0, out)
        self.assertIn("account: 2 -> 1", out)
        self.assertEqual(self.ledger(product)["names"]["account"], 1)
        code, out = run(["ledger", "--tighten"], product)
        self.assertIn("unchanged", out)

    def test_tighten_never_raises(self):
        product = self.product("account\n")
        write(product, "src/lib.rs", "account account\n")
        run(["ledger", "--tighten"], product)
        self.assertEqual(self.ledger(product)["names"]["account"], 1)

    def test_init_adds_missing_names_only(self):
        product = self.product("account task\n")
        path = os.path.join(product, ".spec/ledger.json")
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 5}, "verified": []}))
        code, out = run(["ledger", "--init"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(json.load(open(path))["names"], {"account": 5, "task": 1})

    def test_missing_name_in_ledger_fails(self):
        product = self.product("task\n")
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 0}, "verified": []}))
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["4"])
        self.assertIn("ledger --init", data["errors"][0]["fix"])

    def test_tighten_without_ledger_is_exit_2(self):
        product = self.make_product(self.built_spec(), ledger=False)
        code, out = run(["ledger", "--tighten"], product)
        self.assertEqual(code, 2)
        code, out = run(["check"], product)
        self.assertEqual(code, 2)
        self.assertIn("ledger --init", out)

    def test_diff_base_lists_added_lines(self):
        if shutil.which("git") is None:
            self.skipTest("git is not installed")
        product = self.product("struct AccountRecord;\n")
        git = ["git", "-C", product, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "base"], check=True)
        write(product, "src/lib.rs", "struct AccountRecord;\nfn load(account_id: u32) {}\n")
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual(code, 1)
        e = data["errors"][0]
        self.assertEqual((e["file"], e["line"], e["gate"]), ("src/lib.rs", 2, "4"))
        self.assertEqual(e["message"], 'retired name "account" in account_id')
        self.assertIn("rename to harness_id", e["fix"])
        self.assertIn("add an exception with a reason to .spec/repo.json", e["fix"])
        self.assertEqual(e["detail"], 'glossary: harness (was "account" until 2026-12-07)')
        write(product, "src/new.rs", "\n\nlet accounts = 2;\n")
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual([(x["file"], x["line"]) for x in data["errors"]], [("src/lib.rs", 2), ("src/new.rs", 3)])
        self.assertIn("rename to harnesses", data["errors"][1]["fix"])
        code, out = run(["check", "--diff-base", "no-such-ref"], product)
        self.assertEqual(code, 2)


    def test_first_pin_lists_everything_that_lowers_the_count(self):
        if shutil.which("git") is None:
            self.skipTest("git is not installed")
        root = os.path.join(self.tmp, "product")
        write(root, "src/lib.rs", "struct AccountRecord;\n")
        write(root, "docs/guide.md", "An account.\n")
        git = ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "before any pin"], check=True)
        spec = self.built_spec()
        self.make_product(spec, repo={
            "components": ["core"], "scan": {"exclude": ["docs/**"]},
            "exceptions": [{"name": "account", "path": "src/**", "reason": "renamed with the pool crate"}]})
        code, data = self.check_json(root, "--diff-base", "HEAD")
        self.assertEqual(code, 0, data)
        reviews = [r["message"] for r in data["report"] if r["kind"] == "review"]
        self.assertEqual(reviews, [
            "HEAD has no spec pin; this change adds the first one, at spec %s" % COMMIT[:12],
            "scan.exclude added docs/** since HEAD",
            "exception added for account at src/** since HEAD",
        ])
        # Once the pin is in the base, an unchanged pin lists nothing.
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "pin"], check=True)
        code, data = self.check_json(root, "--diff-base", "HEAD")
        self.assertEqual([r for r in data["report"] if r["kind"] == "review"], [])


class IgnoresAndExceptions(TempDirTest):
    def test_ignore_pattern_removes_only_the_use_it_matches(self):
        product = self.make_product(self.built_spec(), files={
            "a.md": "Your provider account and its account settings.\n",
            "b.rs": "tokio::task::spawn(task)\n",
            "c.md": "The Provider Accounts page.\n",
        })
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"], {"account": 1, "task": 1})

    def test_ignore_is_per_term(self):
        product = self.make_product(self.built_spec(), files={"a.rs": "tokio::task::spawn(account)\n"})
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"], {"account": 1, "task": 0})

    def test_exception_removes_one_name_in_one_path(self):
        spec = self.built_spec()
        repo = {"components": ["core"], "exceptions": [
            {"name": "account", "path": "fixtures/**", "reason": "wire v1 is frozen"}]}
        product = self.make_product(spec, repo=repo, files={
            "fixtures/v1/data.json": '{"account": 1, "task": 2}\n',
            "src/a.rs": "account\n",
        })
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"], {"account": 1, "task": 1})

    def test_exception_without_reason_is_gate_7(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"a.rs": "x\n"})
        write(product, ".spec/repo.json", json.dumps({"components": ["core"], "exceptions": [
            {"name": "account", "path": "a.rs"}, {"name": "account", "path": "b.rs", "reason": " "},
            {"name": "login", "path": "c.rs", "reason": "r"}]}))
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["7", "7", "7"])
        messages = " ".join(e["message"] for e in data["errors"])
        self.assertIn('exception for "account" at "a.rs" has no reason', messages)
        self.assertIn('exception names "login"', messages)


class Scope(TempDirTest):
    def test_include_and_exclude(self):
        spec = self.built_spec()
        repo = {"components": ["core"], "scan": {"include": ["src", "README.md"], "exclude": ["**/fixtures/**", "src/gen/*.rs"]}}
        product = self.make_product(spec, repo=repo, files={
            "src/a.rs": "account\n",
            "src/fixtures/x.rs": "account\n",
            "src/gen/b.rs": "account\n",
            "src/gen/deep/c.rs": "account\n",
            "README.md": "account\n",
            "docs/README.md": "account\n",
            "other.rs": "account\n",
        })
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"]["account"], 3)

    def test_binary_and_large_files_are_skipped(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"a.rs": "account\n"})
        with open(os.path.join(product, "blob.bin"), "wb") as f:
            f.write(b"account\0account")
        with open(os.path.join(product, "big.txt"), "w") as f:
            f.write("account\n" * (300 * 1024))
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        skipped = {r["reason"]: r["files"] for r in data["report"] if r["kind"] == "skipped"}
        self.assertEqual(skipped, {"binary": ["blob.bin"], "large": ["big.txt"]})

    def test_git_ignored_files_are_never_read(self):
        if shutil.which("git") is None:
            self.skipTest("git is not installed")
        spec = self.built_spec()
        product = os.path.join(self.tmp, "product")
        os.makedirs(product)
        subprocess.run(["git", "-C", product, "init", "-q"], check=True)
        write(product, ".gitignore", "/target\n")
        write(product, "target/out.rs", "account account\n")
        write(product, "src/a.rs", "account\n")
        subprocess.run(["git", "-C", product, "add", "-A"], check=True)
        product = self.make_product(spec, files={})
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"]["account"], 1)


class RepoConfig(TempDirTest):
    def test_gate_7_unknown_keys_and_components(self):
        product = self.make_product(self.built_spec())
        write(product, ".spec/repo.json", json.dumps({"components": ["core", "phone"], "colour": 1, "scan": {"only": []}}))
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["7", "7", "7"])
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 0, "task": 0, "login": 0}, "verified": ["nothing.here"], "x": 1}))
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["7"] * 6)

    def test_wrong_types_exit_2(self):
        product = self.make_product(self.built_spec())
        for bad in ('{"components": "core"}', "[]", "{", '{"components": ["core"], "exceptions": {}}'):
            write(product, ".spec/repo.json", bad)
            code, data = self.check_json(product)
            self.assertEqual(code, 2, bad)
        write(product, ".spec/repo.json", '{"components": ["core"]}')
        write(product, ".spec/ledger.json", '{"names": {"account": -1}, "verified": []}')
        code, data = self.check_json(product)
        self.assertEqual(code, 2)


class Evidence(TempDirTest):
    def product(self, pointers, files):
        spec = self.built_spec()
        repo = {"components": ["core"], "evidence": pointers}
        return self.make_product(spec, repo=repo, files=files, ledger=False)

    def test_pointer_resolves_at_any_depth(self):
        product = self.product(
            {"session.rotation.no-stale-stop": [{"kind": "budget", "file": "budgets.json", "key": "rotate_us"}]},
            {"budgets.json": '{"budgets": [{"limits": {"rotate_us": 5}}]}',
             "src/a.rs": "// spec[impl session.rotation.no-stale-stop]\n// spec[verify session.rotation.no-stale-stop]\n"})
        run(["ledger", "--init"], product)
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["verified"], ["session.rotation.no-stale-stop"])
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        code, out = run(["status"], product)
        self.assertIn("session.rotation.no-stale-stop  accepted  core: verified", out)

    def test_gate_5_and_6_when_evidence_goes(self):
        product = self.product(
            {"session.rotation.no-stale-stop": [{"kind": "budget", "file": "budgets.json", "key": "rotate_us"}]},
            {"budgets.json": '{"rotate_us": 5}',
             "src/a.rs": "// spec[verify session.rotation.no-stale-stop]\n"})
        run(["ledger", "--init"], product)
        write(product, "budgets.json", '{"other": 5}')
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["5", "6"])
        self.assertIn('key "rotate_us" is not in budgets.json', data["errors"][0]["message"] + data["errors"][1]["message"])
        write(product, "budgets.json", '{"rotate_us": 5}')
        write(product, "src/a.rs", "// nothing here\n")
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["6"])
        self.assertIn("no verify marker", data["errors"][0]["message"])
        os.remove(os.path.join(product, "budgets.json"))
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["5", "6"])

    def test_pointer_rules_are_gate_7(self):
        product = self.product({
            "session.rotation.no-stale-stop": [
                {"kind": "journey", "file": "j.json", "key": "k"},
                {"kind": "budget", "file": "budgets.json"},
                {"kind": "budget", "file": "notes.md", "key": "x"},
                {"kind": "budget", "file": "../outside.json", "key": "x"},
                {"kind": "budget", "file": "b.json", "key": "x", "extra": 1},
            ],
            "session.budget.stop": [],
            "no.such": [],
        }, {})
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 0, "task": 0}, "verified": []}))
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        messages = "\n".join(e["message"] for e in data["errors"])
        self.assertIn('has kind "journey", which the statement does not require', messages)
        self.assertIn("names the JSON file budgets.json with no key", messages)
        self.assertIn("gives a key for notes.md", messages)
        self.assertIn("is not a relative path", messages)
        self.assertIn('unknown key "extra"', messages)
        self.assertIn("evidence key session.budget.stop was renamed to session.fuel.stop", messages)
        self.assertIn("evidence key no.such is not a statement", messages)


class Report(TempDirTest):
    def test_report_items(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={
            "src/a.rs": "// spec[impl session.fuel.stop+2]\n// a seat for the Agent CLI and profiles\n",
        })
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        items = {(r["kind"], r.get("id") or r.get("synonym")) for r in data["report"]}
        self.assertIn(("no-impl", "session.rotation.no-stale-stop"), items)
        self.assertIn(("no-verify", "session.fuel.stop"), items)
        self.assertNotIn(("no-impl", "naming.site.only"), items)  # applies to web, out of scope
        self.assertIn(("synonym", "seat"), items)
        self.assertIn(("synonym", "agent CLI"), items)
        self.assertIn(("synonym", "profile"), items)

    def test_text_output_folds_long_groups_and_all_lists_them(self):
        spec = self.built_spec(glossary=GLOSSARY + "\nterm[trail]\nThe record of one session.\n- status: proposed\n"
                               "- since: 2026-12-07\n- source: owner 2026-12-07\n- never: history, log\n")
        product = self.make_product(spec, files={
            "notes.md": "A seat, a profile, the agent CLI, some history, a log, and one more log.\n",
        })
        code, data = self.check_json(product)
        synonyms = [r for r in data["report"] if r["kind"] == "synonym"]
        self.assertGreater(len(synonyms), 3, data)
        code, out = run(["check"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("refused synonym"), 1, out)
        self.assertIn("  %d refused synonyms in use: " % len(synonyms), out)
        self.assertIn("and %d more; list them with check --all" % (len(synonyms) - 3), out)
        self.assertIn("in use: log 2, ", out)
        code, out = run(["check", "--all"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("refused synonym"), len(synonyms), out)

    def test_text_output_keeps_a_short_group_whole(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"notes.md": "A seat and a profile.\n"})
        code, out = run(["check"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("refused synonym \""), 2, out)

    def test_uses_lists_files_then_lines(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={
            "docs/a.md": "One account and a second account.\n",
            "docs/b.md": "An account.\nA task here.\n",
            "src/pool.rs": "struct AccountRecord;\n",
        }, repo={"components": ["core"], "exceptions": [
            {"name": "account", "path": "src/**", "reason": "renamed with the pool crate"}]})
        code, out = run(["uses"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), [
            "account: 3, 1 more excepted", "      2  docs/a.md", "      1  docs/b.md",
            "task: 1", "      1  docs/b.md"])
        code, out = run(["uses", "task", "--lines"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), ["task: 1", "  docs/b.md:2  task"])
        code, out = run(["uses", "seat"], product)
        self.assertEqual(code, 2, out)
        self.assertIn("seat is not a retired name in the pinned spec", out)
        self.assertIn("choose one of: account, task", out)

    def test_skipped_files_read_as_a_sentence(self):
        spec = self.built_spec()
        files = {"img/%d.bin" % n: "\x00\x01binary" for n in range(7)}
        product = self.make_product(spec, files=files)
        code, out = run(["check"], product)
        self.assertEqual(code, 0, out)
        self.assertIn("skipped 7 binary files: img/0.bin, img/1.bin, img/2.bin, img/3.bin, img/4.bin, and 2 more", out)
        os.remove(os.path.join(product, "img/0.bin"))
        for n in range(2, 7):
            os.remove(os.path.join(product, "img/%d.bin" % n))
        code, out = run(["check"], product)
        self.assertIn("skipped 1 binary file: img/1.bin\n", out)

    def test_text_output_format(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"src/a.rs": "// spec[impl session.fuel.halt]\n"})
        code, out = run(["check"], product)
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(lines[0], "src/a.rs:1  marker cites session.fuel.halt, which is not in the pinned spec")
        self.assertTrue(lines[1].startswith("  fix: "))
        self.assertEqual(lines[-1], "failed: 1 error")


class EndToEnd(TempDirTest):
    def test_build_sync_check(self):
        spec = self.built_spec()
        code, out = run(["check"], spec)
        self.assertEqual(code, 0, out)
        product = os.path.join(self.tmp, "product")
        write(product, "src/pool.rs", "// spec[impl session.fuel.stop+2]\nstruct Pool { harnesses: Vec<Harness> }\n")
        write(product, "tests/pool.rs", "// spec[verify session.fuel.stop+2]\n#[test] fn stops() {}\n")
        write(product, "docs/notes.md", "Each account maps to one task.\n")
        code, out = run(["sync", os.path.join(spec, "index.json"), "--commit", COMMIT], product)
        self.assertEqual(code, 0, out)
        write(product, ".spec/repo.json", json.dumps({"components": ["core", "tui"]}))
        code, out = run(["ledger", "--init"], product)
        self.assertEqual(code, 0, out)
        ledger = json.load(open(os.path.join(product, ".spec/ledger.json")))
        self.assertEqual(ledger, {"names": {"account": 1, "task": 1}, "verified": ["session.fuel.stop"]})
        code, out = run(["check"], product)
        self.assertEqual(code, 0, out)
        self.assertTrue(out.endswith("passed\n"))
        code, out = run(["status"], product)
        self.assertIn("session.fuel.stop  accepted  core: verified  tui: verified", out)

        # The owner changes the meaning of a statement: the marker goes stale.
        write(spec, "behaviour/main.md", BEHAVIOUR.replace(
            "spec[session.fuel.stop+2]\nWhile a session runs in a mission, the session MUST stop when a turn crosses the budget.",
            "spec[session.fuel.stop+3]\nWhile a session runs in a mission, the session MUST pause when a turn crosses the budget."))
        code, out = run(["build"], spec)
        self.assertEqual(code, 0, out)
        run(["sync", os.path.join(spec, "index.json"), "--commit", "b" * 40], product)
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        self.assertEqual(gates(data), ["3", "3", "6"])

        # A new use of a retired name raises the count.
        write(product, "tests/pool.rs", "// spec[verify session.fuel.stop+3]\n#[test] fn stops_account() {}\n")
        write(product, "src/pool.rs", "// spec[impl session.fuel.stop+3]\nstruct Pool { harnesses: Vec<Harness> }\n")
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["4"])


if __name__ == "__main__":
    unittest.main()
