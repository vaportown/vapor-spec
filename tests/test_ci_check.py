# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""tool/ci-check.sh: the check runs from the spec commit the pin names."""

import json
import os
import shutil
import subprocess
import unittest

from helpers import ROOT, TempDirTest, run, write

SCRIPT = os.path.join(ROOT, "tool", "ci-check.sh")


def git(root, *args):
    done = subprocess.run(
        ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.invalid"] + list(args),
        check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return done.stdout.decode().strip()


@unittest.skipUnless(shutil.which("git") and shutil.which("sh"), "needs git and sh")
class CiCheckTest(TempDirTest):
    def setUp(self):
        super().setUp()
        self.spec = self.built_spec()
        shutil.copytree(os.path.join(ROOT, "tool"), os.path.join(self.spec, "tool"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        git(self.spec, "init", "-q")
        git(self.spec, "add", "-A")
        git(self.spec, "commit", "-q", "-m", "spec")
        self.commit = git(self.spec, "rev-parse", "HEAD")
        self.product = self.make_product(self.spec, files={"README.md": "A harness runs a session.\n"})
        self.pin(self.commit)

    def pin(self, commit):
        path = os.path.join(self.product, ".spec", "lock.json")
        with open(path, encoding="utf-8") as f:
            lock = json.load(f)
        lock["commit"] = commit
        write(self.product, ".spec/lock.json", json.dumps(lock, indent=2) + "\n")

    def run_script(self, *args, spec_dir=True, require_ledger=False):
        env = dict(os.environ)
        env.pop("VAPOR_SPEC_DIR", None)
        env.pop("VAPOR_SPEC_REQUIRE_LEDGER", None)
        if require_ledger:
            env["VAPOR_SPEC_REQUIRE_LEDGER"] = "true"
        if spec_dir:
            env["VAPOR_SPEC_DIR"] = self.spec
        done = subprocess.run(["sh", SCRIPT] + list(args), cwd=self.product, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return done.returncode, done.stdout.decode()

    def test_passes_with_the_tool_of_the_pinned_commit(self):
        code, out = self.run_script()
        self.assertEqual(code, 0, out)
        self.assertIn(self.commit[:12], out)

    def test_runs_the_pinned_tool_not_a_later_one(self):
        # A later spec commit breaks the tool. The pin still names the earlier commit.
        write(self.spec, "tool/vapor_spec/__main__.py", "raise SystemExit(9)\n")
        git(self.spec, "add", "-A")
        git(self.spec, "commit", "-q", "-m", "later")
        code, out = self.run_script()
        self.assertEqual(code, 0, out)

    def test_fails_when_the_pinned_index_was_edited(self):
        path = os.path.join(self.product, ".spec", "index.json")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        write(self.product, ".spec/index.json", text.replace("harness", "harnesz", 1))
        code, out = self.run_script()
        self.assertEqual(code, 1, out)
        self.assertIn(".spec/index.json  differs", out)
        self.assertIn("fix:", out)

    def test_rise_above_the_ledger_fails_through_the_script(self):
        write(self.product, "notes.md", "One account, then another account.\n")
        code, out = self.run_script()
        self.assertEqual(code, 1, out)
        self.assertIn("account", out)

    def test_record_new_coverage_and_keep_it_across_changes(self):
        git(self.product, "init", "-q")
        with open(os.path.join(self.product, ".spec", "ledger.json"), encoding="utf-8") as f:
            initial = f.read()
        write(self.product, "case.rs", "// spec[verify session.fuel.stop+2]\n")
        git(self.product, "add", "-A")
        self.assertEqual(self.run_script()[0], 0)
        code, out = self.run_script(require_ledger=True)
        self.assertEqual(code, 1, out)
        self.assertIn("session.fuel.stop", out)
        self.assertIn("cumulus spec ledger --tighten", out)
        self.assertEqual(run(["ledger", "--tighten"], self.product)[0], 0)
        git(self.product, "add", "-A")
        git(self.product, "commit", "-qm", "record coverage")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 0, out)
        self.assertEqual(git(self.product, "status", "--porcelain"), "")

        # Removing the check and the matching ledger row together used to
        # print a review note and pass. A product which opted in must fail.
        write(self.product, "case.rs", "// removed\n")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 1, out)
        self.assertIn("session.fuel.stop", out)
        write(self.product, ".spec/ledger.json", initial)
        code, out = self.run_script("HEAD")
        self.assertEqual(code, 0, out)
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 1, out)
        self.assertIn("left the verified list", out)

    def test_require_a_lower_count_without_changing_the_checkout(self):
        write(self.product, "case.rs", "one account\n")
        os.remove(os.path.join(self.product, ".spec", "ledger.json"))
        self.assertEqual(run(["ledger", "--init"], self.product)[0], 0)
        write(self.product, "case.rs", "one harness\n")
        self.assertEqual(self.run_script()[0], 0)
        for _ in range(2):
            code, out = self.run_script(require_ledger=True)
            self.assertEqual(code, 1, out)
            self.assertIn("below the ledger", out)

    def test_a_ledger_without_names_protects_both_kinds_of_progress(self):
        git(self.product, "init", "-q")
        write(self.product, "case.rs", "// spec[verify session.fuel.stop+2]\n")
        write(self.product, ".spec/ledger.json", '{"verified":["session.fuel.stop"]}\n')
        git(self.product, "add", "-A")
        git(self.product, "commit", "-qm", "record only verification")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 0, out)
        for source, ledger, message in [
                ("// removed\n", {}, "session.fuel.stop"),
                ("// spec[verify session.fuel.stop+2]\n// one account\n",
                 {"names": {"account": 1}, "verified": ["session.fuel.stop"]}, "account")]:
            with self.subTest(message=message):
                write(self.product, "case.rs", source)
                write(self.product, ".spec/ledger.json", json.dumps(ledger))
                code, out = self.run_script("HEAD", require_ledger=True)
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)

    def test_first_pin_has_no_base_ledger(self):
        git(self.product, "init", "-q")
        git(self.product, "commit", "--allow-empty", "-qm", "before the first pin")
        git(self.product, "add", "-A")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 0, out)
        git(self.product, "rm", "-qf", "README.md")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 0, out)
        # A skipped binary contributes its path, but no scanned text file.
        write(self.product, "account.bin", "\0a")
        write(self.product, ".spec/ledger.json", '{"names":{"account":1}}')
        git(self.product, "add", "-A")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 0, out)

    def test_a_broken_base_ledger_is_not_a_first_pin(self):
        git(self.product, "init", "-q")
        write(self.product, ".spec/ledger.json", '{"verified":"bad"}')
        git(self.product, "add", "-A")
        git(self.product, "commit", "-qm", "incomplete base")
        write(self.product, ".spec/ledger.json", "{}")
        code, out = self.run_script("HEAD", require_ledger=True)
        self.assertEqual(code, 2, out)
        self.assertIn("base ledger", out)

    def test_partial_or_inconsistent_results_for_the_correct_pin_fail(self):
        write(self.spec, "tool/vapor_spec/__main__.py",
              "import json\n"
              "report = json.load(open('report.json'))\n"
              "report['summary']['pinned']['commit'] = json.load(open('.spec/lock.json'))['commit']\n"
              "print(json.dumps(report))\n")
        git(self.spec, "commit", "-qam", "replay partial results")
        self.pin(git(self.spec, "rev-parse", "HEAD"))
        for field in ("files", "names", "sha256", "lower count", "omitted name", "invalid files"):
            with self.subTest(field=field):
                code, report = self.check_json(self.product)
                self.assertEqual(code, 0)
                summary = report["summary"]
                if field == "sha256":
                    summary["pinned"][field] = "0" * 64
                elif field == "lower count":
                    summary["names"]["account"]["ledger"] = 1
                    write(self.product, ".spec/ledger.json", '{"names":{"account":1}}')
                elif field == "omitted name":
                    del summary["names"]["account"]
                elif field == "invalid files":
                    summary["files"] = False
                else:
                    del summary[field]
                write(self.product, "report.json", json.dumps(report))
                code, out = self.run_script(require_ledger=True)
                os.remove(os.path.join(self.product, "report.json"))
                write(self.product, ".spec/ledger.json", "{}")
                self.assertNotEqual(code, 0, out)

    def test_a_missing_report_cannot_pass_the_required_ledger_check(self):
        write(self.spec, "tool/vapor_spec/__main__.py", "print('{}')\n")
        git(self.spec, "commit", "-qam", "no report")
        self.pin(git(self.spec, "rev-parse", "HEAD"))
        code, out = self.run_script(require_ledger=True)
        self.assertEqual(code, 2, out)
        self.assertIn("report", out)

    def test_a_report_from_a_different_pin_is_refused(self):
        code, report = self.check_json(self.product)
        self.assertEqual(code, 0)
        write(self.spec, "tool/vapor_spec/__main__.py", f"print({json.dumps(report)!r})\n")
        git(self.spec, "commit", "-qam", "old report")
        self.pin(git(self.spec, "rev-parse", "HEAD"))
        code, out = self.run_script(require_ledger=True)
        self.assertEqual(code, 2, out)
        self.assertIn("report", out)

    def test_an_interrupted_checker_cannot_pass_by_printing_a_report(self):
        write(self.spec, "tool/vapor_spec/__main__.py", "print('{}')\nraise SystemExit(9)\n")
        git(self.spec, "commit", "-qam", "interrupted")
        self.pin(git(self.spec, "rev-parse", "HEAD"))
        self.assertEqual(self.run_script(require_ledger=True)[0], 9)

    def test_unknown_commit_is_a_usage_error(self):
        self.pin("b" * 40)
        code, out = self.run_script()
        self.assertEqual(code, 2, out)
        self.assertIn("fix:", out)

    def test_a_lock_without_a_commit_is_a_usage_error(self):
        self.pin("main")
        code, out = self.run_script()
        self.assertEqual(code, 2, out)
        self.assertIn("holds no spec commit", out)

    def test_missing_pin_is_a_usage_error(self):
        os.remove(os.path.join(self.product, ".spec", "lock.json"))
        code, out = self.run_script()
        self.assertEqual(code, 2, out)
        self.assertIn("is missing", out)


if __name__ == "__main__":
    unittest.main()
