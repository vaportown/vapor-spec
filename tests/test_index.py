# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""build: the index, its hashes, and the spec repository's rules."""

import json
import os
import unittest

from helpers import BEHAVIOUR, GLOSSARY, TempDirTest, run, write
from vapor_spec.index import load_spec, text_hash


class Build(TempDirTest):
    def test_writes_deterministic_index(self):
        root = self.built_spec()
        with open(os.path.join(root, "index.json"), encoding="utf-8") as f:
            first = f.read()
        data = json.loads(first)
        self.assertEqual(data["format"], 1)
        self.assertEqual(sorted(data), ["areas", "components", "format", "statements", "terms"])
        stmt = data["statements"]["session.fuel.stop"]
        self.assertEqual(stmt["version"], 2)
        self.assertEqual(stmt["hash"], text_hash(stmt["text"]))
        self.assertEqual(stmt["was"], ["session.budget.stop"])
        self.assertEqual(data["terms"]["harness"]["was"], ["account"])
        self.assertEqual(first, json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n")
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)
        with open(os.path.join(root, "index.json"), encoding="utf-8") as f:
            self.assertEqual(f.read(), first)

    def test_hash_ignores_line_wrapping(self):
        root = self.built_spec()
        before = json.load(open(os.path.join(root, "index.json")))["statements"]["naming.site.only"]["hash"]
        write(root, "behaviour/main.md", BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST\n   use glossary   terms."))
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)
        after = json.load(open(os.path.join(root, "index.json")))["statements"]["naming.site.only"]["hash"]
        self.assertEqual(before, after)

    def test_check_flag(self):
        root = self.built_spec()
        code, out = run(["build", "--check"], root)
        self.assertEqual(code, 0, out)
        write(root, "glossary.md", GLOSSARY.replace("One conversation with a harness.", "One conversation, on a harness."))
        code, out = run(["build", "--check"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("index.json differs from a fresh build", out)

    def test_text_change_at_same_version_fails(self):
        root = self.built_spec()
        changed = BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST use the glossary's terms.")
        write(root, "behaviour/main.md", changed)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("text of naming.site.only changed at version 1", out)
        self.assertIn("spec[naming.site.only+2]", out)
        code, out = run(["check"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("changed at version 1", out)

    def test_editorial_records_the_old_hash(self):
        root = self.built_spec()
        old = json.load(open(os.path.join(root, "index.json")))["statements"]["naming.site.only"]["hash"]
        write(root, "behaviour/main.md", BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST use the glossary's terms."))
        code, out = run(["build", "--editorial"], root)
        self.assertEqual(code, 0, out)
        stmt = json.load(open(os.path.join(root, "index.json")))["statements"]["naming.site.only"]
        self.assertEqual(stmt["editorial"], [old])
        code, out = run(["check"], root)
        self.assertEqual(code, 0, out)

    def test_version_bump_passes(self):
        root = self.built_spec()
        write(root, "behaviour/main.md", BEHAVIOUR.replace(
            "spec[naming.site.only]\nThe site MUST use glossary terms.", "spec[naming.site.only+2]\nThe site MUST use only glossary terms."))
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)

    def test_version_may_not_fall(self):
        root = self.built_spec()
        write(root, "behaviour/main.md", BEHAVIOUR.replace("spec[session.fuel.stop+2]", "spec[session.fuel.stop]"))
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("went from version 2 back to 1", out)

    def test_removed_statement_fails_and_rename_passes(self):
        root = self.built_spec()
        removed = BEHAVIOUR.split("spec[naming.site.only]")[0]
        write(root, "behaviour/main.md", removed)
        code, out = run(["build"], root)
        self.assertEqual(code, 1, out)
        self.assertIn("statement naming.site.only was removed", out)
        renamed = BEHAVIOUR.replace("spec[naming.site.only]", "spec[naming.site.terms]").replace(
            "- applies: web\n", "- applies: web\n- was: naming.site.only\n")
        write(root, "behaviour/main.md", renamed)
        code, out = run(["build"], root)
        self.assertEqual(code, 0, out)


class Rules(TempDirTest):
    def problems(self, **kw):
        root = self.make_spec(**kw)
        code, out = run(["build"], root)
        return code, out

    def test_duplicate_ids(self):
        code, out = self.problems(behaviour=BEHAVIOUR + BEHAVIOUR.split("# Sessions\n")[1].split("spec[session.fuel")[0])
        self.assertEqual(code, 1)
        self.assertIn("statement id session.rotation.no-stale-stop is used twice", out)

    def test_duplicate_terms_case_insensitive(self):
        extra = "\nterm[Harness]\nAgain.\n- status: proposed\n- since: 2026-12-07\n- source: owner 2026-12-07\n"
        code, out = self.problems(glossary=GLOSSARY + extra)
        self.assertIn('term "Harness" is defined twice', out)

    def test_retired_name_claimed_twice_or_current(self):
        extra = ("\nterm[login]\nA login.\n- status: ruled\n- since: 2026-12-07\n- source: owner 2026-12-07\n"
                 "- was: account\n- was: session\n")
        code, out = self.problems(glossary=GLOSSARY + extra)
        self.assertIn('retired name "account" is also retired by term[harness]', out)
        self.assertIn('retired name "session" is the name of term[session]', out)

    def test_first_segment(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("spec[naming.site.only]", "spec[widget.site.only]"))
        self.assertIn('first segment "widget" of widget.site.only is neither a glossary term nor an area', out)

    def test_multi_word_term_as_first_segment(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("spec[naming.site.only]", "spec[needs-you.site.only]"))
        self.assertEqual(code, 0, out)

    def test_repository_and_language_segments(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("spec[naming.site.only]", "spec[naming.app.rust]"))
        self.assertIn('segment "app" of naming.app.rust names a repository', out)
        self.assertIn('segment "rust" of naming.app.rust names a language', out)

    def test_unknown_component(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- applies: web", "- applies: web, phone"))
        self.assertIn('unknown component "phone" in naming.site.only', out)

    def test_missing_decision_source(self):
        code, out = self.problems(glossary=GLOSSARY.replace(
            "- source: owner 2026-12-07\n- was: task", "- source: decisions/0002-session-name.md\n- was: task"))
        self.assertEqual(code, 1)
        self.assertIn("source decisions/0002-session-name.md does not exist", out)

    def test_existing_decision_source(self):
        record = ("# 0002. Session name\n\n## Status\n\naccepted\n\n## Context\n\n## Decision\n\n"
                  "## Alternatives\n\n## Consequences\n")
        code, out = self.problems(
            glossary=GLOSSARY.replace("- source: owner 2026-12-07\n- was: task", "- source: decisions/0002-session-name.md\n- was: task"),
            extra={"decisions/0002-session-name.md": record})
        self.assertEqual(code, 0, out)

    def test_superseded_by_missing_decision(self):
        record = ("# 0002. Session name\n\n## Status\n\nsuperseded by 0009\n\n## Context\n\n## Decision\n\n"
                  "## Alternatives\n\n## Consequences\n")
        code, out = self.problems(extra={"decisions/0002-session-name.md": record})
        self.assertIn("superseded by 0009, which does not exist", out)

    def test_replaced_by_rules(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- replaced-by: routing.plan.store", "- replaced-by: routing.plan.gone"))
        self.assertIn("replaced-by routing.plan.gone does not exist", out)
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- replaced-by: routing.plan.store", "- replaced-by: session.budget.stop"))
        self.assertIn("(it was renamed to session.fuel.stop)", out)
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- status: retired", "- status: accepted"))
        self.assertIn("routing.old.rule has replaced-by but its status is accepted", out)
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- replaced-by: routing.plan.store", "- replaced-by: routing.old.rule"))
        self.assertIn("routing.old.rule is replaced by itself", out)

    def test_former_id_reuse(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("- was: session.budget.stop", "- was: naming.site.only"))
        self.assertIn("former id naming.site.only of session.fuel.stop is the id of a current statement", out)

    def test_retired_name_in_statement(self):
        code, out = self.problems(behaviour=BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST list each account."))
        self.assertEqual(code, 1)
        self.assertIn('behaviour/main.md:', out)
        self.assertIn('retired name "account" in spec[naming.site.only]: "list each account."', out)
        self.assertIn("glossary: harness (was \"account\" until 2026-12-07)", out)

    def test_retired_name_in_quotes_and_exempt_fields_passes(self):
        behaviour = BEHAVIOUR.replace("The site MUST use glossary terms.", 'The site MUST NOT say "account" or “tasks”.').replace(
            "- applies: web\n", "- applies: web\n- note: the old word account appears here\n")
        code, out = self.problems(behaviour=behaviour)
        self.assertEqual(code, 0, out)

    def test_retired_name_inside_an_ignore_pattern_passes(self):
        behaviour = BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST name the provider account.")
        extra = ("\nterm[provider account on x.example]\nA provider account at a dotted site.\n"
                 "- status: proposed\n- since: 2026-12-10\n- source: owner 2026-12-10\n")
        code, out = self.problems(behaviour=behaviour, glossary=GLOSSARY + extra)
        self.assertNotIn("retired name", out)
        self.assertNotIn("term name", out)
        behaviour = BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST name the provider account and each account.")
        code, out = self.problems(behaviour=behaviour)
        self.assertIn('retired name "account" in spec[naming.site.only]', out)

    def test_retired_name_in_term_text_and_never_field(self):
        glossary = GLOSSARY.replace("The state of a session that cannot continue", "The state of a task that cannot continue")
        code, out = self.problems(glossary=glossary)
        self.assertIn('retired name "task" in term[needs you]', out)
        glossary = GLOSSARY.replace("- never: profile, seat, agent CLI", "- never: profile, seat, task slot")
        code, out = self.problems(glossary=glossary)
        self.assertIn('retired name "task" in term[harness]', out)

    def test_proposed_terms_are_not_gated(self):
        glossary = GLOSSARY.replace("- since: 2026-12-07\n- source: owner 2026-12-07\n- was: task",
                                    "- since: 2026-12-07\n- source: owner 2026-12-07\n- was: task").replace(
            "term[session]\nOne conversation with a harness.\n- status: ruled", "term[session]\nOne conversation with a harness.\n- status: proposed")
        behaviour = BEHAVIOUR.replace("The site MUST use glossary terms.", "The site MUST name each task.")
        code, out = self.problems(glossary=glossary, behaviour=behaviour)
        self.assertEqual(code, 0, out)

    def test_malformed_exits_2_and_writes_nothing(self):
        root = self.make_spec(behaviour=BEHAVIOUR.replace("- status: proposed", "- status: maybe"))
        code, out = run(["build"], root)
        self.assertEqual(code, 2, out)
        self.assertFalse(os.path.exists(os.path.join(root, "index.json")))

    def test_load_spec_reports_every_problem_with_a_line(self):
        root = self.make_spec(behaviour=BEHAVIOUR.replace("- applies: web", "- applies: web, phone"))
        spec = load_spec(root)
        self.assertTrue(spec.problems)
        for p in spec.problems:
            self.assertTrue(p.file and p.line >= 1 and p.fix)


if __name__ == "__main__":
    unittest.main()
