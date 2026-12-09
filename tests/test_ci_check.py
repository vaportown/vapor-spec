# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""tool/ci-check.sh: the check runs from the spec commit the pin names."""

import json
import os
import shutil
import subprocess
import unittest

from helpers import ROOT, TempDirTest, write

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

    def run_script(self, *args, spec_dir=True):
        env = dict(os.environ)
        env.pop("VAPOR_SPEC_DIR", None)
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
