# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""The command line, the launchers, the zipapp, speed, and this repository's own files."""

import json
import os
import re
import subprocess
import sys
import time
import unittest

from helpers import COMMIT, ROOT, TOOL, TempDirTest, run, write
from vapor_spec.scan import Scanner, NameRule, list_files


class Queries(TempDirTest):
    def test_terms(self):
        spec = self.built_spec()
        code, out = run(["terms"], spec)
        self.assertEqual(code, 0)
        self.assertIn("harness (ruled)  was: account  never: profile, seat, agent CLI", out)
        self.assertIn("needs you (proposed)", out)

    def test_show_statement_term_retired_name_and_former_id(self):
        spec = self.built_spec()
        code, out = run(["show", "session.fuel.stop+2"], spec)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("spec[session.fuel.stop+2]  accepted"))
        code, out = run(["show", "HARNESS"], spec)
        self.assertIn("term[harness]", out)
        code, out = run(["show", "account"], spec)
        self.assertIn('"account" is a retired name; the term is harness', out)
        code, out = run(["show", "session.budget.stop"], spec)
        self.assertIn("session.budget.stop was renamed to session.fuel.stop", out)
        code, out = run(["show", "nothing"], spec)
        self.assertEqual(code, 2)

    def test_find(self):
        spec = self.built_spec()
        code, out = run(["find", "router", "plan"], spec)
        self.assertEqual(out.strip().splitlines(), ["spec[routing.plan.store]  The router MUST store its plan note in the trail."])
        code, out = run(["find", "zzz"], spec)
        self.assertEqual(out, "no matches\n")

    def test_status_proposed(self):
        spec = self.built_spec()
        code, out = run(["status", "--proposed"], spec)
        self.assertIn("term[needs you]", out)
        self.assertIn("spec[routing.plan.store]", out)
        code, out = run(["status", "--proposed", "--json"], spec)
        self.assertEqual([r["id"] for r in json.loads(out)["proposed"]], ["needs you", "routing.plan.store"])

    def test_queries_in_product_read_the_pinned_index(self):
        spec = self.built_spec()
        product = self.make_product(spec)
        code, out = run(["show", "harness"], product)
        self.assertEqual(code, 0)
        code, out = run(["status", "--json"], product)
        ids = [r["id"] for r in json.loads(out)["statements"]]
        self.assertNotIn("naming.site.only", ids)

    def test_queries_from_a_subdirectory(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"src/deep/a.rs": "x\n"})
        code, out = run(["check"], os.path.join(product, "src", "deep"))
        self.assertEqual(code, 0, out)


class ExitCodes(TempDirTest):
    def test_outside_any_repository(self):
        code, out = run(["check"], self.tmp)
        self.assertEqual(code, 2)
        self.assertIn("no spec repository or .spec directory", out)

    def test_wrong_repository_kind(self):
        spec = self.built_spec()
        product = self.make_product(spec)
        self.assertEqual(run(["build"], product)[0], 2)
        self.assertEqual(run(["ledger", "--init"], spec)[0], 2)

    def test_bad_arguments(self):
        with self.assertRaises(SystemExit) as ctx:
            run(["ledger"], self.tmp)
        self.assertEqual(ctx.exception.code, 2)
        with self.assertRaises(SystemExit) as ctx:
            run(["nonsense"], self.tmp)
        self.assertEqual(ctx.exception.code, 2)

    def test_json_envelope(self):
        spec = self.built_spec()
        product = self.make_product(spec, files={"a.rs": "// spec[impl no.such]\n"})
        code, out = run(["check", "--json"], product)
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(sorted(data), ["errors", "exit", "mode", "ok", "report", "summary"])
        self.assertEqual((data["ok"], data["exit"], data["mode"]), (False, 1, "product"))
        self.assertEqual(sorted(data["errors"][0]), ["file", "fix", "gate", "line", "malformed", "message"])

    def test_spec_check_diff_base(self):
        spec = self.built_spec()
        git = ["git", "-C", spec, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(git + ["init", "-q"], check=True)
        subprocess.run(git + ["add", "-A"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "base"], check=True)
        path = os.path.join(spec, "behaviour/main.md")
        text = open(path).read().replace("The site MUST use glossary terms.", "The site MUST use the terms.")
        write(spec, "behaviour/main.md", text)
        self.assertEqual(run(["build", "--editorial"], spec)[0], 0)
        code, out = run(["check", "--diff-base", "HEAD"], spec)
        self.assertEqual(code, 0, out)
        text = text.replace("The router MUST store its plan note in the trail.", "The router MUST keep its plan note.")
        write(spec, "behaviour/main.md", text)
        self.assertEqual(run(["build", "--editorial"], spec)[0], 0)
        write(spec, "index.json", open(os.path.join(spec, "index.json")).read().replace('"editorial": [\n        "sha256', '"editorial": [\n        "sha255'))
        code, out = run(["check", "--diff-base", "HEAD"], spec)
        self.assertEqual(code, 1, out)
        self.assertIn("changed at version 1", out)


class Launchers(TempDirTest):
    def test_directory_and_module_launchers(self):
        spec = self.built_spec()
        for argv, env in (
            ([sys.executable, os.path.join(TOOL, "vapor_spec"), "terms"], None),
            ([sys.executable, "-m", "vapor_spec", "terms"], dict(os.environ, PYTHONPATH=TOOL)),
        ):
            proc = subprocess.run(argv, cwd=spec, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn(b"harness (ruled)", proc.stdout)

    def test_zipapp_is_reproducible_and_runs(self):
        out_a = os.path.join(self.tmp, "a", "vapor-spec.pyz")
        out_b = os.path.join(self.tmp, "b", "vapor-spec.pyz")
        for out in (out_a, out_b):
            subprocess.run([sys.executable, os.path.join(TOOL, "package.py"), "--output", out], check=True,
                           stdout=subprocess.DEVNULL)
        with open(out_a, "rb") as a, open(out_b, "rb") as b:
            self.assertEqual(a.read(), b.read())
        spec = self.built_spec()
        product = os.path.join(self.tmp, "product")
        os.makedirs(product)
        proc = subprocess.run([sys.executable, out_a, "sync", os.path.join(spec, "index.json"), "--commit", COMMIT],
                              cwd=product, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        proc = subprocess.run([sys.executable, out_a, "check"], cwd=product, stdout=subprocess.PIPE)
        self.assertEqual(proc.returncode, 2)
        self.assertIn(b".spec/repo.json is missing", proc.stdout)


class Speed(TempDirTest):
    def test_three_thousand_files_in_a_few_seconds(self):
        root = os.path.join(self.tmp, "big")
        line = "let account_id = task.run(AccountRecord::new()); // log the board history and profile\n"
        filler = "fn compute(x: u32) -> u32 { x * 2 + permission_check(admission) }\n"
        body = (filler * 40 + line) * 5
        for i in range(3000):
            write(root, "src/m%02d/f%04d.rs" % (i % 50, i), body)
        rules = [NameRule("account", "harness", "2026-12-07", None, []), NameRule("task", "session", "2026-12-07", None, [])]
        synonyms = [("harness", "profile"), ("trail", "history"), ("trail", "log"), ("Forum", "board"), ("client", "agent CLI")]
        start = time.perf_counter()
        result = Scanner(rules, synonyms, []).scan(root, list_files(root))
        elapsed = time.perf_counter() - start
        self.assertEqual(result.files, 3000)
        self.assertEqual(len(result.occurrences), 3000 * 5 * 3)
        self.assertLess(elapsed, 5.0, "scan took %.2f s" % elapsed)


class Readme(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            cls.readme = f.read()

    def test_statement_lookup_matches_the_cli(self):
        code, output = run(["show", "trail.identity.one-per-session"], ROOT)
        self.assertEqual(code, 0, output)
        self.assertIn("```text\n" + output + "```", self.readme)

    def test_every_behaviour_file_has_one_row(self):
        with open(os.path.join(ROOT, "index.json"), encoding="utf-8") as f:
            statements = json.load(f)["statements"]
        links = re.findall(r"^\| \[[^\]]+\]\((behaviour/[^)]+\.md)\)", self.readme, re.MULTILINE)
        self.assertCountEqual(links, {s["file"] for s in statements.values()})


class HouseRules(unittest.TestCase):
    """Authored files follow the writing rules and hold no machine paths."""

    BANNED = ("simply", "just", "easily", "robust", "powerful", "seamless", "leverage", "lightweight",
              "effortlessly", "utilize", "delve")

    def authored(self):
        for rel in ["README.md", "FORMAT.md", ".gitignore", "behaviour/naming.md"]:
            yield rel
        for base in ("tool", "tests"):
            for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, base)):
                dirnames[:] = [d for d in dirnames if d != "__pycache__"]
                for name in filenames:
                    if name.endswith(".py"):
                        yield os.path.relpath(os.path.join(dirpath, name), ROOT)

    def test_no_em_dashes_machine_paths_or_banned_words(self):
        home = "/" + "Users" + "/"
        word_re = re.compile(r"\b(%s)\b" % "|".join(self.BANNED), re.IGNORECASE)
        for rel in self.authored():
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn(chr(0x2014), text, rel)
            self.assertNotIn(home, text, rel)
            if rel != os.path.join("tests", "test_cli.py"):
                self.assertIsNone(word_re.search(text), "%s: %s" % (rel, word_re.search(text)))


if __name__ == "__main__":
    unittest.main()
