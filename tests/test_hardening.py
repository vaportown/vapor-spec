# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Regression tests for review findings. Each test failed before its fix."""

import hashlib
import json
import os
import re
import subprocess
import time
import unittest
from unittest import mock

from helpers import BEHAVIOUR, COMMIT, GLOSSARY, ROOT, TempDirTest, run, write
from vapor_spec.index import render
from vapor_spec.parse import parse_terms
from vapor_spec.scan import NameRule, Scanner, ScanResult, added_lines

ROTATION = "spec[session.rotation.no-stale-stop]\nWhen a replacement is staged, the original session MUST NOT be stopped.\n"
FIELDS = "- status: accepted\n- source: owner 2026-12-07\n- applies: web\n- evidence: test\n"


def git(root, *args):
    subprocess.run(["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"] + list(args),
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def commit(root, message="change"):
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", message)


def gates(data):
    return sorted(e.get("gate", "") for e in data["errors"])


def kinds(data):
    return sorted(r["kind"] for r in data["report"])


def rehash(product, data):
    """Write a pinned index in the canonical form and update the lock, as a hand edit would."""
    raw = render(data).encode("utf-8")
    with open(os.path.join(product, ".spec/index.json"), "wb") as f:
        f.write(raw)
    lock_path = os.path.join(product, ".spec/lock.json")
    lock = json.load(open(lock_path))
    lock["sha256"] = hashlib.sha256(raw).hexdigest()
    write(product, ".spec/lock.json", json.dumps(lock, indent=2, sort_keys=True) + "\n")


def pinned(product):
    return json.load(open(os.path.join(product, ".spec/index.json"), encoding="utf-8"))


class ScanSpeed(unittest.TestCase):
    def test_long_line_repeating_the_start_of_a_phrase_scans_in_linear_time(self):
        scanner = Scanner([NameRule("account", "harness", "2026-12-07", None, [])], [("client", "agent CLI")], [])
        result = ScanResult()
        start = time.perf_counter()
        scanner.scan_text("long.txt", "agent " * 6000 + "agent CLI\n", result)
        elapsed = time.perf_counter() - start
        self.assertLess(elapsed, 1.0, "scan took %.2f s" % elapsed)
        self.assertEqual(len(result.synonyms[("client", "agent CLI")]), 1)


class EntrySyntax(TempDirTest):
    def build_with(self, extra):
        root = self.make_spec(behaviour=BEHAVIOUR + extra)
        return run(["build"], root)

    def test_indented_marker_is_an_error(self):
        code, out = self.build_with("\n## Ghost\n\n  spec[naming.ghost.rule]\nThe site MUST be fast.\n" + FIELDS)
        self.assertEqual(code, 2, out)
        self.assertIn("behaviour/main.md:", out)
        self.assertIn("column 0", out)

    def test_spaced_or_capitalized_marker_is_an_error(self):
        for marker in ("spec [naming.space.rule]", "Spec[naming.space.rule]"):
            code, out = self.build_with("\n## Odd\n\n%s\nThe site MUST be fast.\n%s" % (marker, FIELDS))
            self.assertEqual(code, 2, marker + "\n" + out)
            self.assertIn("column 0", out)

    def test_field_outside_an_entry_is_an_error(self):
        code, out = self.build_with("\n## Notes\n\n- status: accepted\n")
        self.assertEqual(code, 2, out)
        self.assertIn("outside an entry", out)

    def test_commentary_bullets_that_are_not_fields_pass(self):
        code, out = self.build_with("\n## Notes\n\n- one idea per statement\n- core: the daemon\n")
        self.assertEqual(code, 0, out)

    def test_byte_order_mark_is_read(self):
        root = self.make_spec(extra={"behaviour/bom.md": "﻿spec[naming.bom.rule]\nThe site MUST be fast.\n" + FIELDS})
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)
        self.assertIn("naming.bom.rule", json.load(open(os.path.join(root, "index.json")))["statements"])

    def test_fenced_examples_are_commentary(self):
        example = "\n## Example\n\n```markdown\nspec[naming.fence.rule]\nThe site MUST x.\n- status: accepted\n```\n"
        root = self.make_spec(behaviour=BEHAVIOUR + example,
                              glossary=GLOSSARY + "\n## Example\n\n~~~\nterm[fenced]\nNot a term.\n~~~\n")
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)
        data = json.load(open(os.path.join(root, "index.json")))
        self.assertNotIn("naming.fence.rule", data["statements"])
        self.assertNotIn("fenced", data["terms"])


class Renames(TempDirTest):
    def test_former_ids_follow_the_same_statement(self):
        root = self.built_spec()
        path = os.path.join(root, "index.json")
        with open(path, "rb") as f:
            before = f.read()
        alias = "- was: session.budget.stop\n"
        unclaimed = BEHAVIOUR.replace(alias, "")
        for action, body in (
            ("move", unclaimed + alias),
            ("reuse", unclaimed + "\nspec[session.budget.stop]\nA session MUST start.\n" + FIELDS),
            ("swap", BEHAVIOUR.replace("session.budget.stop", "session.fuel.stop").replace(
                "session.fuel.stop+2", "session.budget.stop+2")),
        ):
            with self.subTest(action=action):
                write(root, "behaviour/main.md", body)
                code, out = run(["build", "--editorial"], root)
                self.assertEqual(code, 1, out)
                self.assertIn("former id session.budget.stop", out)
                with open(path, "rb") as f:
                    self.assertEqual(f.read(), before)
        # Consolidation keeps the retired row and its own aliases.
        retired = BEHAVIOUR.replace(
            "the budget.\n- status: accepted", "the budget.\n- status: retired\n- replaced-by: naming.site.only")
        write(root, "behaviour/main.md", retired)
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)

    def test_consolidation_cannot_choose_a_predecessor_by_order(self):
        root = self.built_spec()
        without_site = BEHAVIOUR.split("spec[naming.site.only]")[0]
        for current, former in (
            ("session.fuel.stop", ["naming.site.only"]),
            ("session.fuel.halt", ["session.fuel.stop", "naming.site.only"]),
            ("session.fuel.halt", ["naming.site.only", "session.fuel.stop"]),
        ):
            with self.subTest(current=current, former=former):
                body = without_site.replace("session.fuel.stop+2", current + "+2")
                body = body.replace("- was: session.budget.stop", "- was: session.budget.stop\n" +
                                    "\n".join("- was: " + name for name in former))
                write(root, "behaviour/main.md", body)
                code, out = run(["build", "--editorial"], root)
                self.assertEqual(code, 1, out)
                self.assertIn("naming.site.only, session.fuel.stop", out)

    def test_renamed_statement_keeps_its_version_rules(self):
        root = self.built_spec()
        renamed = BEHAVIOUR.replace(
            ROTATION,
            "spec[session.rotation.keep-original]\nWhen a replacement is staged, the original session MAY be stopped.\n"
            "- was: session.rotation.no-stale-stop\n")
        write(root, "behaviour/main.md", renamed)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("text of session.rotation.keep-original (was session.rotation.no-stale-stop) changed at version 1", out)
        write(root, "behaviour/main.md", renamed.replace("[session.rotation.keep-original]", "[session.rotation.keep-original+2]"))
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)

    def test_second_rename_keeps_the_first_former_id(self):
        root = self.built_spec()
        first = BEHAVIOUR.replace(ROTATION, ROTATION.replace("no-stale-stop", "keep-original")
                                  + "- was: session.rotation.no-stale-stop\n")
        write(root, "behaviour/main.md", first)
        self.assertEqual(run(["build"], root)[0], 0)
        second = BEHAVIOUR.replace(ROTATION, ROTATION.replace("no-stale-stop", "keep-first")
                                   + "- was: session.rotation.keep-original\n")
        write(root, "behaviour/main.md", second)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("former id session.rotation.no-stale-stop", out)
        both = second.replace("- was: session.rotation.keep-original\n",
                              "- was: session.rotation.keep-original\n- was: session.rotation.no-stale-stop\n")
        write(root, "behaviour/main.md", both)
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)


class SpecDiffBase(TempDirTest):
    def test_ambiguous_history_has_no_wording_or_field_report(self):
        root = self.git_spec()
        for first, second in (("session.fuel.stop", "naming.site.only"),
                              ("naming.site.only", "session.fuel.stop")):
            with self.subTest(first=first):
                body = BEHAVIOUR.split("spec[naming.site.only]")[0]
                body = body.replace("session.fuel.stop+2", "session.fuel.halt+2")
                body = body.replace("the budget.", "the limit.").replace("core, tui", "tui")
                body = body.replace("- was: session.budget.stop",
                                    "- was: session.budget.stop\n- was: %s\n- was: %s" % (first, second))
                write(root, "behaviour/main.md", body)
                os.remove(os.path.join(root, "index.json"))
                self.assertEqual(run(["build"], root)[0], 0)
                code, out = run(["check", "--diff-base", "HEAD"], root)
                self.assertEqual(code, 1, out)
                self.assertIn("combines previous ids", out)
                self.assertNotIn("report:", out)

    def test_rebuilt_index_cannot_hide_an_alias_transfer(self):
        root = self.git_spec()
        os.remove(os.path.join(root, "index.json"))
        alias = "- was: session.budget.stop\n"
        write(root, "behaviour/main.md", BEHAVIOUR.replace(alias, "") + alias)
        self.assertEqual(run(["build"], root)[0], 0)
        code, out = run(["check", "--diff-base", "HEAD"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("former id session.budget.stop", out)

    def git_spec(self):
        root = self.built_spec()
        git(root, "init", "-q")
        commit(root, "base")
        return root

    def edit(self, root, old, new, *build_args):
        path = os.path.join(root, "behaviour/main.md")
        write(root, "behaviour/main.md", open(path).read().replace(old, new))
        code, out = run(["build"] + list(build_args), root)
        self.assertEqual(code, 0, out)
        commit(root)

    def test_two_editorial_builds_since_ref(self):
        root = self.git_spec()
        self.edit(root, "The site MUST use glossary terms.", "The site MUST use the glossary terms.", "--editorial")
        self.edit(root, "The site MUST use the glossary terms.", "The site MUST use the glossary's terms.", "--editorial")
        self.assertEqual(run(["check"], root)[0], 0)
        code, out = run(["check", "--diff-base", "HEAD~2"], root)
        self.assertEqual(code, 0, out)
        self.assertIn("wording-only edit of naming.site.only", out)
        self.assertIn("The site MUST use glossary terms.", out)

    def test_version_bump_then_editorial_build(self):
        root = self.git_spec()
        self.edit(root, "spec[naming.site.only]\nThe site MUST use glossary terms.",
                  "spec[naming.site.only+2]\nThe site MUST use only glossary terms.")
        self.edit(root, "The site MUST use only glossary terms.", "The site MUST use glossary terms only.", "--editorial")
        code, out = run(["check", "--diff-base", "HEAD~2"], root)
        self.assertEqual(code, 0, out)

    def test_field_changes_are_reported(self):
        root = self.git_spec()
        self.edit(root, "- applies: web\n- evidence: test", "- applies: web\n- evidence: none")
        code, out = run(["check", "--json", "--diff-base", "HEAD~1"], root)
        data = json.loads(out)
        self.assertEqual(code, 0, out)
        self.assertIn("fields", kinds(data))
        self.assertIn("evidence of naming.site.only changed from test to none", out)

    def test_deleted_index_hides_nothing_from_diff_base(self):
        root = self.git_spec()
        os.remove(os.path.join(root, "index.json"))
        write(root, "behaviour/main.md", BEHAVIOUR.replace("MUST NOT be stopped", "MAY be stopped"))
        self.assertEqual(run(["build"], root)[0], 0)
        self.assertEqual(run(["check"], root)[0], 0)
        code, out = run(["check", "--diff-base", "HEAD"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("changed at version 1", out)


class Crashes(TempDirTest):
    def test_non_utf8_glossary_is_exit_2_with_a_line(self):
        root = self.built_spec()
        with open(os.path.join(root, "glossary.md"), "ab") as f:
            f.write(b"\nCaf\xe9\n")
        code, out = run(["check", "--json"], root)
        data = json.loads(out)
        self.assertEqual(code, 2)
        self.assertEqual(data["errors"][0]["file"], "glossary.md")
        self.assertGreater(data["errors"][0]["line"], 1)

    def test_missing_pinned_index_is_exit_2(self):
        product = self.make_product(self.built_spec())
        os.remove(os.path.join(product, ".spec/index.json"))
        code, out = run(["check", "--json"], product)
        self.assertEqual(code, 2)
        self.assertIn(".spec/index.json is missing", json.loads(out)["errors"][0]["message"])

    def test_deeply_nested_evidence_file_fails_gate_5(self):
        spec = self.built_spec()
        repo = {"components": ["core"], "evidence": {
            "session.rotation.no-stale-stop": [{"kind": "budget", "file": "c.json", "key": "x"}]}}
        product = self.make_product(spec, repo=repo, files={"c.json": "[" * 200000 + "]" * 200000})
        code, out = run(["check", "--json"], product)
        data = json.loads(out)
        self.assertEqual(code, 1, out)
        self.assertEqual(gates(data), ["5"])
        self.assertIn("nests too deeply", out)

    def test_index_list_items_are_type_checked(self):
        product = self.make_product(self.built_spec())
        data = pinned(product)
        data["statements"]["session.fuel.stop"]["was"] = [1]
        rehash(product, data)
        code, out = run(["check", "--json"], product)
        self.assertEqual(code, 2, out)
        self.assertIn("wrong type", out)

    def test_directory_where_a_file_belongs(self):
        product = self.make_product(self.built_spec())
        os.remove(os.path.join(product, ".spec/repo.json"))
        os.makedirs(os.path.join(product, ".spec/repo.json"))
        code, out = run(["check", "--json"], product)
        self.assertEqual(code, 2, out)
        self.assertIn("cannot read", out)
        spec = self.built_spec()
        os.makedirs(os.path.join(spec, "behaviour/x.md"))
        code, out = run(["build"], spec)
        self.assertEqual(code, 2, out)
        self.assertIn("behaviour/x.md", out)

    def test_unexpected_error_exits_2_and_writes_json(self):
        product = self.make_product(self.built_spec())
        with mock.patch("vapor_spec.cli.check_product", side_effect=RuntimeError("boom")):
            code, out = run(["check", "--json"], product)
        data = json.loads(out)
        self.assertEqual(code, 2)
        self.assertFalse(data["ok"])
        self.assertIn("internal error", data["errors"][0]["message"])


class PinnedSpec(TempDirTest):
    def git_product(self, files=None):
        spec = self.built_spec()
        product = self.make_product(spec, files=files or {"src/a.rs": "let account = 1;\n"}, ledger=False)
        git(product, "init", "-q")
        commit(product, "files")
        self.assertEqual(run(["ledger", "--init"], product)[0], 0)
        commit(product, "base")
        return spec, product

    def test_hand_formatted_index_fails_gate_1(self):
        product = self.make_product(self.built_spec())
        raw = (json.dumps(pinned(product), indent=1) + "\n").encode("utf-8")
        with open(os.path.join(product, ".spec/index.json"), "wb") as f:
            f.write(raw)
        lock = json.load(open(os.path.join(product, ".spec/lock.json")))
        lock["sha256"] = hashlib.sha256(raw).hexdigest()
        write(product, ".spec/lock.json", json.dumps(lock))
        code, data = self.check_json(product)
        self.assertEqual(code, 1, data)
        self.assertEqual(gates(data), ["1"])
        self.assertIn("not in the form vapor-spec build writes", data["errors"][0]["message"])

    def test_check_prints_the_pinned_spec_and_counts(self):
        product = self.make_product(self.built_spec(), files={"src/a.rs": "let account = 1; let accounts = 2;\n"})
        code, out = run(["check"], product)
        self.assertEqual(code, 0, out)
        self.assertIn("pinned spec %s" % COMMIT[:12], out)
        self.assertIn("account: 2, ledger 2", out)
        self.assertIn("scanned 1 file", out)
        code, data = self.check_json(product)
        self.assertEqual(data["summary"]["pinned"]["commit"], COMMIT)
        self.assertEqual(data["summary"]["names"]["account"], {"count": 2, "excepted": 0, "ledger": 2})
        self.assertEqual(data["summary"]["files"], 1)

    def test_index_edit_under_the_same_commit_fails_with_diff_base(self):
        _, product = self.git_product()
        data = pinned(product)
        data["terms"]["harness"]["was"] = []
        data["terms"]["harness"]["status"] = "proposed"
        rehash(product, data)
        ledger = json.load(open(os.path.join(product, ".spec/ledger.json")))
        del ledger["names"]["account"]
        write(product, ".spec/ledger.json", json.dumps(ledger))
        self.assertEqual(run(["check"], product)[0], 0)
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual(code, 1, data)
        self.assertIn("1", gates(data))
        self.assertTrue(any("same spec commit" in e["message"] for e in data["errors"]), data)

    def test_new_sync_lists_what_changed(self):
        spec, product = self.git_product()
        write(spec, "behaviour/main.md", BEHAVIOUR + "\nspec[naming.new.rule]\nThe site MUST be fast.\n" + FIELDS)
        self.assertEqual(run(["build"], spec)[0], 0)
        self.assertEqual(run(["sync", os.path.join(spec, "index.json"), "--commit", "b" * 40], product)[0], 0)
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual(code, 0, data)
        messages = " ".join(r["message"] for r in data["report"] if r["kind"] == "pinned-spec")
        self.assertIn("aaaaaaaaaaaa to bbbbbbbbbbbb", messages)
        self.assertIn("added statement naming.new.rule", messages)

    def test_unknown_ledger_name_fix_points_at_the_pinned_spec(self):
        product = self.make_product(self.built_spec())
        write(product, ".spec/ledger.json", json.dumps({"names": {"widget": 1}, "verified": []}))
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["7"])
        self.assertIn("sync", data["errors"][0]["fix"])


class LedgerHistory(TempDirTest):
    MARKED = "let account = 1; let accounts = 2;\n// spec[impl session.fuel.stop+2]\n// spec[verify session.fuel.stop+2]\n"

    def git_product(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"src/a.rs": self.MARKED}, ledger=False)
        git(product, "init", "-q")
        commit(product, "files")
        self.assertEqual(run(["ledger", "--init"], product)[0], 0)
        commit(product, "base")
        return product

    def ledger(self, product):
        return json.load(open(os.path.join(product, ".spec/ledger.json")))

    def test_raised_count_fails_with_diff_base(self):
        product = self.git_product()
        led = self.ledger(product)
        led["names"]["account"] = 5
        write(product, ".spec/ledger.json", json.dumps(led))
        commit(product)
        self.assertEqual(run(["check"], product)[0], 0)
        code, data = self.check_json(product, "--diff-base", "HEAD~1")
        self.assertEqual(code, 1, data)
        self.assertEqual(gates(data), ["4"])
        self.assertIn("rose from 2 to 5", data["errors"][0]["message"])

    def test_init_after_deleting_an_entry_fails_with_diff_base(self):
        product = self.git_product()
        led = self.ledger(product)
        del led["names"]["account"]
        write(product, ".spec/ledger.json", json.dumps(led))
        write(product, "src/b.rs", "let account = 3;\n")
        git(product, "add", "src/b.rs")
        self.assertEqual(run(["ledger", "--init"], product)[0], 0)
        self.assertEqual(run(["check"], product)[0], 0)
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual(code, 1, data)
        self.assertIn("rose from 2 to 3", " ".join(e["message"] for e in data["errors"]))

    def test_scope_verified_and_exception_changes_are_reported(self):
        product = self.git_product()
        self.assertEqual(self.ledger(product)["verified"], ["session.fuel.stop"])
        write(product, ".spec/repo.json", json.dumps({
            "components": ["core", "tui"], "scan": {"exclude": ["src/a.rs"]},
            "exceptions": [{"name": "account", "path": "**", "reason": "x"}]}))
        led = self.ledger(product)
        led["verified"] = []
        write(product, ".spec/ledger.json", json.dumps(led))
        code, data = self.check_json(product, "--diff-base", "HEAD")
        self.assertEqual(code, 0, data)
        review = " ".join(r["message"] for r in data["report"] if r["kind"] == "review")
        self.assertIn("scan.exclude added src/a.rs", review)
        self.assertIn("exception added for account at **", review)
        self.assertIn("session.fuel.stop left the verified list", review)

    def test_exception_that_matches_no_file_is_reported(self):
        spec = self.built_spec()
        product = self.make_product(spec, repo={"components": ["core"], "exceptions": [
            {"name": "account", "path": "gone/**", "reason": "old fixtures"}]})
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        self.assertIn("unused-exception", kinds(data))


class Evidence(TempDirTest):
    def test_verified_without_a_pointer_for_its_kind_is_reported(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={
            "src/a.rs": "// spec[impl session.rotation.no-stale-stop]\n// spec[verify session.rotation.no-stale-stop]\n"},
            ledger=False)
        write(product, ".spec/ledger.json", json.dumps({"names": {}, "verified": []}))
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)
        no_pointer = [r for r in data["report"] if r["kind"] == "no-pointer"]
        self.assertEqual(len(no_pointer), 1, data["report"])
        self.assertIn("budget", no_pointer[0]["message"])
        newly = [r for r in data["report"] if r["kind"] == "newly-verified"][0]
        self.assertIn("src/a.rs:2", newly["message"])

    def test_pointer_to_a_directory(self):
        spec = self.built_spec()
        repo = {"components": ["core"], "evidence": {
            "session.rotation.no-stale-stop": [{"kind": "budget", "file": "src"}]}}
        product = self.make_product(spec, repo=repo, files={"src/a.rs": "\n"})
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["5"])
        self.assertIn("src is not a file", data["errors"][0]["message"])

    def test_pointer_through_a_link_that_leaves_the_repository(self):
        spec = self.built_spec()
        outside = write(self.tmp, "outside.txt", "budget\n")
        repo = {"components": ["core"], "evidence": {
            "session.rotation.no-stale-stop": [{"kind": "budget", "file": "budget.txt"}]}}
        product = self.make_product(spec, repo=repo)
        os.symlink(outside, os.path.join(product, "budget.txt"))
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["5"])
        self.assertIn("outside the repository", data["errors"][0]["message"])


class MarkersAndDiffs(TempDirTest):
    def test_letter_before_spec_is_not_a_marker(self):
        product = self.make_product(self.built_spec(), files={"a.rs": "// éspec[impl no.such.rule]\n"})
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)

    def test_added_lines_in_paths_with_spaces_and_quoted_characters(self):
        root = os.path.join(self.tmp, "repo")
        names = ["my file.rs", "tab\there.rs", 'quote"d.rs', "über.rs"]
        for name in names:
            write(root, name, "one\n")
        git(root, "init", "-q")
        commit(root, "base")
        for name in names:
            write(root, name, "one\ntwo\n")
        added, err = added_lines(root, "HEAD")
        self.assertEqual(err, "")
        for name in names:
            self.assertIn(2, added.get(name, set()), (name, sorted(added)))

    def test_git_error_prints_one_line(self):
        product = self.make_product(self.built_spec())
        code, out = run(["check", "--diff-base", "HEAD"], product)
        self.assertEqual(code, 2, out)
        self.assertNotIn("usage:", out)

    def test_ledger_init_reads_tracked_files_only(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"src/a.rs": "let account = 1;\n"}, ledger=False)
        git(product, "init", "-q")
        commit(product, "base")
        write(product, "src/new.rs", "let account = 2;\n")
        code, out = run(["ledger", "--init"], product)
        self.assertEqual(code, 0, out)
        self.assertEqual(json.load(open(os.path.join(product, ".spec/ledger.json")))["names"]["account"], 1)
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["4"])

    def test_ledger_and_status_refuse_an_index_that_does_not_match_the_lock(self):
        product = self.make_product(self.built_spec())
        with open(os.path.join(product, ".spec/index.json"), "a", encoding="utf-8") as f:
            f.write(" ")
        for argv in (["ledger", "--tighten"], ["status"]):
            code, out = run(argv, product)
            self.assertEqual(code, 2, out)
            self.assertIn("does not match the hash", out)


class SpecRules(TempDirTest):
    def build(self, **kw):
        return run(["build"], self.make_spec(**kw))

    def test_retired_name_in_a_statement_id(self):
        code, out = self.build(behaviour=BEHAVIOUR + "\nspec[naming.account.rule]\nThe site MUST be fast.\n" + FIELDS)
        self.assertEqual(code, 1, out)
        self.assertIn("id naming.account.rule holds the retired name \"account\"", out)

    def test_term_names_are_unique_after_mapping_spaces_to_hyphens(self):
        extra = "\nterm[needs-you]\nThe same state.\n- status: proposed\n- since: 2026-12-07\n- source: owner 2026-12-07\n"
        code, out = self.build(glossary=GLOSSARY + extra)
        self.assertEqual(code, 1, out)
        self.assertIn("defined twice", out)

    def test_more_language_segments(self):
        for lang in ("objc", "csharp", "php"):
            code, out = self.build(behaviour=BEHAVIOUR + "\nspec[naming.%s.rule]\nThe site MUST be fast.\n%s" % (lang, FIELDS))
            self.assertEqual(code, 1, out)
            self.assertIn("names a language", out)

    def test_new_statement_may_not_start_above_version_1(self):
        root = self.built_spec()
        write(root, "behaviour/main.md", BEHAVIOUR + "\nspec[naming.new.rule+2]\nThe site MUST be fast.\n" + FIELDS)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("new statement naming.new.rule starts at version 2", out)


class Messages(TempDirTest):
    def test_one_occurrence_is_singular(self):
        product = self.make_product(self.built_spec(), files={"a.rs": "\n"})
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 0, "task": 0}, "verified": []}))
        write(product, "a.rs", "account\n")
        code, data = self.check_json(product)
        self.assertEqual(gates(data), ["4"])
        self.assertIn("1 occurrence,", data["errors"][0]["message"])

    def test_exception_with_no_name(self):
        product = self.make_product(self.built_spec(), repo={"components": ["core"], "exceptions": [{"path": "src"}]},
                                    ledger=False)
        write(product, ".spec/ledger.json", json.dumps({"names": {}, "verified": []}))
        code, data = self.check_json(product)
        messages = " ".join(e["message"] for e in data["errors"])
        self.assertNotIn("None", messages)
        self.assertIn("no name", messages)

    def test_context_keeps_the_original_text(self):
        root = self.make_spec(behaviour=BEHAVIOUR + "\nspec[naming.tick.rule]\nThe `account` MUST be fast.\n" + FIELDS)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("\"The `account` MUST be\"", out)

    def test_skipped_link_is_listed(self):
        product = self.make_product(self.built_spec(), files={"a.rs": "\n"})
        os.symlink("a.rs", os.path.join(product, "b.rs"))
        code, data = self.check_json(product)
        skipped = [r for r in data["report"] if r["kind"] == "skipped"]
        self.assertEqual([(r["reason"], r["files"]) for r in skipped], [("link", ["b.rs"])])


class IgnoreBySpan(unittest.TestCase):
    def test_ignore_covers_only_the_use_inside_its_match(self):
        rule = NameRule("task", "session", "2026-12-07", None, [re.compile(r"\bTask\s*\{")])
        result = ScanResult()
        Scanner([rule], [], []).scan_text("a.swift", "Task { await store.focusTask(task) }\n", result)
        self.assertEqual([o.identifier for o in result.occurrences], ["focusTask", "task"])


class PathNames(TempDirTest):
    def test_file_and_directory_names_count(self):
        product = self.make_product(self.built_spec(), files={
            "src/tasks/run.rs": "fn run() {}\n", "src/tasks/more.rs": "\n", "src/AccountsView.swift": "\n"})
        led = json.load(open(os.path.join(product, ".spec/ledger.json")))
        self.assertEqual(led["names"], {"account": 1, "task": 1})
        write(product, ".spec/ledger.json", json.dumps({"names": {"account": 0, "task": 0}, "verified": []}))
        code, data = self.check_json(product)
        self.assertEqual(code, 1)
        write(product, ".spec/repo.json", json.dumps({"components": ["core"], "exceptions": [
            {"name": "task", "path": "src/tasks", "reason": "renamed in the next change"},
            {"name": "account", "path": "src/AccountsView.swift", "reason": "renamed in the next change"}]}))
        code, data = self.check_json(product)
        self.assertEqual(code, 0, data)


class GlossaryPatterns(unittest.TestCase):
    """The ignore patterns in glossary.md, on lines the name-check trial measured."""

    CASES = [
        ("let id = resp.task.id;", "task", 1),
        ("Task { await store.focusTask(task) }", "task", 2),
        ("    .task { await load() }", "task", 0),
        ("reaperTask?.cancel()", "task", 0),
        ("indexTask = nil", "task", 0),
        ("tokio::task::spawn(async move {})", "task", 0),
        ("for t in forum_tasks {", "task", 0),
        ("let rows = ForumTask::list();", "task", 0),
        ("settle those before anything reads the task list", "task", 1),
        ("handle the task-notification event", "task", 0),
        ("try await withThrowingTaskGroup(of: Int.self) { group in", "task", 0),
        ("Selects the best fallback tier for a cross-provider account", "account", 1),
        ("an eligible provider account", "account", 1),
        ("the codex account/read method", "account", 0),
        ("sign in to the vapor.town account", "account", 0),
        ("Two account records", "account", 1),
    ]

    def test_patterns_on_measured_lines(self):
        with open(os.path.join(ROOT, "glossary.md"), encoding="utf-8") as f:
            terms, _ = parse_terms("glossary.md", f.read())
        rules = [NameRule(old, t.name, t.since, t.kept, [re.compile(p) for p, _ in t.ignore])
                 for t in terms if t.status == "ruled" for old, _ in t.was]
        scanner = Scanner(rules, [], [])
        for line, name, want in self.CASES:
            result = ScanResult()
            scanner.scan_text("a.txt", line + "\n", result)
            got = len([o for o in result.occurrences if o.name == name])
            self.assertEqual(got, want, line)


if __name__ == "__main__":
    unittest.main()
