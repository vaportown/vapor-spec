# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""The entry parser: every key, every error."""

import textwrap
import unittest

import helpers  # noqa: F401  (puts the tool on the path)
from vapor_spec.parse import (
    parse_components,
    parse_decision,
    parse_marker_id,
    parse_statements,
    parse_terms,
    split_entries,
)

TERM = textwrap.dedent("""\
    term[harness]
    One AI subscription profile
    set up on a machine.
    - status: ruled
    - since: 2026-12-07
    - source: owner 2026-12-07
    - was: account
    - was: login
    - kept: "account" stays for the provider login.
    - never: profile, seat
    - ignore: (?i)provider account
    - ignore: \\bbilling account\\b
    - note: first note
    - note: second note
    """)

STATEMENT = textwrap.dedent("""\
    spec[mission.fuel.stop+3]
    While a session runs in a mission, the session MUST stop.
    - status: retired
    - source: decisions/0004-fuel-limits.md
    - applies: core, tui
    - evidence: test, model
    - critical: yes
    - was: mission.budget.stop
    - was: fuel.budget.stop
    - replaced-by: mission.fuel.halt
    - note: a note
    """)


def messages(problems):
    return [p.message for p in problems]


class TermParsing(unittest.TestCase):
    def test_every_term_key(self):
        terms, problems = parse_terms("glossary.md", TERM)
        self.assertEqual(problems, [])
        t = terms[0]
        self.assertEqual(t.name, "harness")
        self.assertEqual(t.text, "One AI subscription profile set up on a machine.")
        self.assertEqual(t.status, "ruled")
        self.assertEqual(t.since, "2026-12-07")
        self.assertEqual(t.source, ("owner 2026-12-07", 6))
        self.assertEqual([n for n, _ in t.was], ["account", "login"])
        self.assertEqual(t.kept, '"account" stays for the provider login.')
        self.assertEqual(t.never, ["profile", "seat"])
        self.assertEqual([p for p, _ in t.ignore], ["(?i)provider account", "\\bbilling account\\b"])
        self.assertEqual(t.note, ["first note", "second note"])
        self.assertEqual(t.line, 1)

    def test_name_with_spaces_and_hyphens(self):
        text = "term[needs you]\nA state.\n- status: ruled\n- since: 2026-12-07\n- source: owner 2026-12-07\n"
        terms, problems = parse_terms("g.md", text)
        self.assertEqual(problems, [])
        self.assertEqual(terms[0].name, "needs you")
        terms, problems = parse_terms("g.md", text.replace("needs you", "vapor-trail-ui"))
        self.assertEqual(problems, [])

    def test_bad_term_names(self):
        for bad in ("needs  you", " harness", "harness!", "", "a_b"):
            text = "term[%s]\nA state.\n- status: ruled\n- since: 2026-12-07\n- source: owner 2026-12-07\n" % bad
            _, problems = parse_terms("g.md", text)
            self.assertTrue(any("term name" in m for m in messages(problems)), bad)

    def test_unknown_key(self):
        _, problems = parse_terms("g.md", TERM + "- colour: blue\n")
        self.assertIn('unknown key "colour" in term[harness]', messages(problems))
        self.assertTrue(problems[0].malformed)
        self.assertEqual(problems[0].line, 15)

    def test_statement_key_in_term(self):
        _, problems = parse_terms("g.md", TERM + "- applies: core\n")
        self.assertIn('unknown key "applies" in term[harness]', messages(problems))

    def test_missing_required_keys(self):
        _, problems = parse_terms("g.md", "term[x]\nText.\n")
        got = messages(problems)
        for key in ("status", "since", "source"):
            self.assertIn('term[x] has no "%s" field' % key, got)

    def test_duplicate_single_keys(self):
        for key, value in (("status", "ruled"), ("since", "2026-12-07"), ("source", "owner 2026-12-07"),
                           ("kept", "x"), ("never", "y")):
            _, problems = parse_terms("g.md", TERM + "- %s: %s\n" % (key, value))
            self.assertTrue(any("more than 1 \"%s\"" % key in m for m in messages(problems)), key)

    def test_bad_values(self):
        cases = [
            ("- status: ruled", "- status: maybe", "is not ruled or proposed"),
            ("- since: 2026-12-07", "- since: 2026-13-07", "is not a valid YYYY-MM-DD date"),
            ("- since: 2026-12-07", "- since: 7 Dec", "is not a valid YYYY-MM-DD date"),
            ("- source: owner 2026-12-07", "- source: the owner", "neither 'owner YYYY-MM-DD'"),
            ("- source: owner 2026-12-07", "- source: owner 2026-02-30", "source date"),
            ("- was: account", "- was: Account", "must be one lowercase word"),
            ("- was: account", "- was: two words", "must be one lowercase word"),
            ("- was: account", "- was: login", "listed twice"),
            ("- never: profile, seat", "- never: profile, , seat", "empty item"),
            ("- never: profile, seat", "- never: seat, seat", "listed twice"),
            ("- ignore: (?i)provider account", "- ignore: (unclosed", "does not compile"),
        ]
        for old, new, expect in cases:
            _, problems = parse_terms("g.md", TERM.replace(old, new, 1))
            self.assertTrue(any(expect in m for m in messages(problems)), (new, messages(problems)))
            self.assertTrue(all(p.malformed for p in problems))

    def test_decision_source_is_accepted(self):
        terms, problems = parse_terms("g.md", TERM.replace("owner 2026-12-07", "decisions/0002-harness-names.md"))
        self.assertEqual(problems, [])
        self.assertEqual(terms[0].source[0], "decisions/0002-harness-names.md")

    def test_no_text(self):
        _, problems = parse_terms("g.md", "term[x]\n- status: ruled\n- since: 2026-12-07\n- source: owner 2026-12-07\n")
        self.assertIn("term[x] has no text", messages(problems))


class StatementParsing(unittest.TestCase):
    def test_every_statement_key(self):
        statements, problems = parse_statements("behaviour/x.md", STATEMENT)
        self.assertEqual(problems, [])
        s = statements[0]
        self.assertEqual((s.id, s.version), ("mission.fuel.stop", 3))
        self.assertEqual(s.status, "retired")
        self.assertEqual(s.source[0], "decisions/0004-fuel-limits.md")
        self.assertEqual(s.applies, ["core", "tui"])
        self.assertEqual(s.evidence, ["test", "model"])
        self.assertTrue(s.critical)
        self.assertEqual([w for w, _ in s.was], ["mission.budget.stop", "fuel.budget.stop"])
        self.assertEqual(s.replaced_by[0], "mission.fuel.halt")
        self.assertEqual(s.note, ["a note"])

    def test_defaults(self):
        text = "spec[a.b]\nText MUST hold.\n- status: accepted\n- source: owner 2026-12-07\n- applies: core\n- evidence: none\n"
        statements, problems = parse_statements("b.md", text)
        self.assertEqual(problems, [])
        s = statements[0]
        self.assertEqual(s.version, 1)
        self.assertFalse(s.critical)
        self.assertIsNone(s.replaced_by)
        self.assertEqual(s.evidence, ["none"])

    def test_bad_values(self):
        cases = [
            ("- status: retired", "- status: done", "is not accepted, proposed, or retired"),
            ("- evidence: test, model", "- evidence: test, vibes", "unknown evidence kind \"vibes\""),
            ("- evidence: test, model", "- evidence: none, test", "'none' is combined"),
            ("- evidence: test, model", "- evidence: test, test", "listed twice"),
            ("- applies: core, tui", "- applies: Core", "is not a component name"),
            ("- applies: core, tui", "- applies: core,", "empty item"),
            ("- critical: yes", "- critical: true", "must be 'yes'"),
            ("- was: mission.budget.stop", "- was: Mission.Budget", "is not a valid id"),
            ("- was: mission.budget.stop", "- was: fuel.budget.stop", "listed twice"),
            ("- replaced-by: mission.fuel.halt", "- replaced-by: x", "is not a valid id"),
        ]
        for old, new, expect in cases:
            _, problems = parse_statements("b.md", STATEMENT.replace(old, new, 1))
            self.assertTrue(any(expect in m for m in messages(problems)), (new, messages(problems)))

    def test_missing_and_duplicate_keys(self):
        _, problems = parse_statements("b.md", "spec[a.b]\nText.\n")
        got = messages(problems)
        for key in ("status", "source", "applies", "evidence"):
            self.assertIn('spec[a.b] has no "%s" field' % key, got)
        _, problems = parse_statements("b.md", STATEMENT + "- replaced-by: a.b\n")
        self.assertTrue(any('more than 1 "replaced-by"' in m for m in messages(problems)))

    def test_term_key_in_statement(self):
        _, problems = parse_statements("b.md", STATEMENT + "- since: 2026-12-07\n")
        self.assertIn('unknown key "since" in spec[mission.fuel.stop+3]', messages(problems))


class EntryStructure(unittest.TestCase):
    def test_entry_ends_at_heading_and_next_marker(self):
        text = textwrap.dedent("""\
            spec[a.b]
            First.
            - status: accepted
            ## Next
            Commentary that is not part of any entry.
            - this bullet is commentary too
            spec[a.c]
            Second.
            - status: accepted
            spec[a.d]
            Third.
            """)
        entries, problems = split_entries("b.md", text, "spec")
        self.assertEqual(problems, [])
        self.assertEqual([e.inner for e in entries], ["a.b", "a.c", "a.d"])
        self.assertEqual([len(e.fields) for e in entries], [1, 1, 0])

    def test_text_after_fields_is_an_error(self):
        text = "spec[a.b]\nFirst.\n- status: accepted\n\nA stray paragraph.\n"
        _, problems = split_entries("b.md", text, "spec")
        self.assertEqual(messages(problems), ["text after the fields of spec[a.b]"])
        self.assertEqual(problems[0].line, 5)

    def test_blank_lines_between_fields_are_allowed(self):
        text = "spec[a.b]\nFirst.\n- status: accepted\n\n- source: owner 2026-12-07\n"
        entries, problems = split_entries("b.md", text, "spec")
        self.assertEqual(problems, [])
        self.assertEqual(len(entries[0].fields), 2)

    def test_malformed_field(self):
        for bad in ("- status accepted", "- Status: accepted", "- status:", "- status: accepted ", "-"):
            _, problems = split_entries("b.md", "spec[a.b]\nText.\n%s\n" % bad, "spec")
            self.assertTrue(any("malformed field" in m for m in messages(problems)), bad)

    def test_marker_must_stand_alone(self):
        for bad in ("spec[a.b] trailing", "spec[a.b]]", "spec[a[b]"):
            _, problems = split_entries("b.md", bad + "\nText.\n", "spec")
            self.assertEqual(messages(problems), ["marker must stand alone on its line"], bad)

    def test_indented_marker_is_an_error(self):
        entries, problems = split_entries("b.md", "  spec[a.b]\nText.\n", "spec")
        self.assertEqual(entries, [])
        self.assertEqual([(p.line, p.malformed) for p in problems], [(1, True)])

    def test_wrong_marker_kind(self):
        _, problems = split_entries("glossary.md", "spec[a.b]\nText.\n", "term")
        self.assertIn("spec[...] entry in a file that holds term[...] entries", messages(problems))
        _, problems = split_entries("b.md", "term[x]\nText.\n", "spec")
        self.assertIn("term[...] entry in a file that holds spec[...] entries", messages(problems))

    def test_crlf_line_endings(self):
        terms, problems = parse_terms("g.md", TERM.replace("\n", "\r\n"))
        self.assertEqual(problems, [])
        self.assertEqual(terms[0].never, ["profile", "seat"])


class Ids(unittest.TestCase):
    def test_valid_ids(self):
        for inner, want in (("a.b", ("a.b", 1)), ("a.b.c.d", ("a.b.c.d", 1)), ("mission.fuel.stop+2", ("mission.fuel.stop", 2)),
                            ("a-b.c2.d-e-f", ("a-b.c2.d-e-f", 1)), ("x.y+10", ("x.y", 10))):
            self.assertEqual(parse_marker_id(inner)[0], want, inner)

    def test_invalid_ids(self):
        for inner in ("a", "a.b.c.d.e", "A.b", "a..b", "a.-b", "a.b-", "a.b--c", "a_b.c", "a.b c", ".a.b", "a.b."):
            parsed, reason = parse_marker_id(inner)
            self.assertIsNone(parsed, inner)
            self.assertIn("segments", reason)

    def test_invalid_versions(self):
        for inner in ("a.b+1", "a.b+0", "a.b+02", "a.b+", "a.b+x", "a.b+-2"):
            parsed, reason = parse_marker_id(inner)
            self.assertIsNone(parsed, inner)
            self.assertIn("version", reason)


class Decisions(unittest.TestCase):
    GOOD = textwrap.dedent("""\
        # 0004. Fuel limits apply only in missions

        ## Status

        accepted

        ## Context

        ```sh
        # a shell comment, not a heading
        ```

        ## Decision

        Text.

        ### A detail

        ## Alternatives

        ## Consequences
        """)

    def test_good_record(self):
        d, problems = parse_decision("decisions/0004-fuel.md", "0004-fuel.md", self.GOOD)
        self.assertEqual(problems, [])
        self.assertEqual((d.number, d.title, d.status), ("0004", "Fuel limits apply only in missions", "accepted"))

    def test_superseded(self):
        d, problems = parse_decision("decisions/0004-fuel.md", "0004-fuel.md",
                                     self.GOOD.replace("\naccepted\n", "\nsuperseded by 0007\n"))
        self.assertEqual(problems, [])
        self.assertEqual(d.superseded_by, "0007")

    def test_errors(self):
        cases = [
            ("0004-fuel.md", self.GOOD.replace("# 0004.", "# 0005."), "does not read '0004. Title'"),
            ("0004-fuel.md", self.GOOD.replace("## Context", "## Background"), "sections are"),
            ("0004-fuel.md", self.GOOD.replace("## Alternatives\n", ""), "sections are"),
            ("0004-fuel.md", self.GOOD + "\n## Extra\n", "sections are"),
            ("0004-fuel.md", self.GOOD.replace("\naccepted\n", "\ndone\n"), "is not proposed, accepted"),
            ("0004-fuel.md", "## Status\n", "does not start with"),
            ("0004-fuel.md", self.GOOD + "\n# Another title\n", "second level-1 heading"),
        ]
        for name, text, expect in cases:
            _, problems = parse_decision("decisions/" + name, name, text)
            self.assertTrue(any(expect in m for m in messages(problems)), (expect, messages(problems)))

    def test_bad_file_name(self):
        for name in ("4-fuel.md", "0004_fuel.md", "0004-Fuel.md", "0004.md"):
            d, problems = parse_decision("decisions/" + name, name, self.GOOD)
            self.assertIsNone(d)
            self.assertIn("is not NNNN-slug.md", problems[0].message)


class Components(unittest.TestCase):
    def test_good(self):
        text = '{"components": {"core": {"repositories": ["org/app"], "is": "Core"}}, "areas": ["naming"]}'
        comps, areas, problems = parse_components("components.json", text)
        self.assertEqual(problems, [])
        self.assertEqual(comps["core"]["repositories"], ["org/app"])
        self.assertEqual(areas, ["naming"])

    def test_errors(self):
        cases = [
            ("{", "not valid JSON"),
            ("[]", "top level is not an object"),
            ('{"components": {}, "areas": []}', "'components' is missing"),
            ('{"components": {"core": {"repositories": ["org/app"], "is": "C"}}, "areas": [], "x": 1}', 'unknown key "x"'),
            ('{"components": {"Core": {"repositories": ["org/app"], "is": "C"}}}', "component name"),
            ('{"components": {"core": {"repositories": ["app"], "is": "C"}}}', "needs 'repositories'"),
            ('{"components": {"core": {"repositories": ["org/app"]}}}', "needs 'is'"),
            ('{"components": {"core": {"repositories": ["org/app"], "is": "C", "owner": "x"}}}', 'unknown key "owner"'),
            ('{"components": {"core": {"repositories": ["org/app"], "is": "C"}}, "areas": ["A b"]}', "is not an id segment"),
            ('{"components": {"core": {"repositories": ["org/app"], "is": "C"}}, "areas": ["a", "a"]}', "listed twice"),
        ]
        for text, expect in cases:
            _, _, problems = parse_components("components.json", text)
            self.assertTrue(any(expect in m for m in messages(problems)), (text, messages(problems)))
            self.assertTrue(all(p.malformed for p in problems))


if __name__ == "__main__":
    unittest.main()
