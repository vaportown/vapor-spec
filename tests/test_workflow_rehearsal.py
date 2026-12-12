import copy
import sys
import unittest
from unittest.mock import patch

if sys.version_info < (3, 11):
    raise unittest.SkipTest("Portable workflow fixtures require Python 3.11 or later.")

from fixtures.workflows import preview, rehearsal


class ReleaseGuideRehearsal(unittest.TestCase):
    def setUp(self):
        self.case = rehearsal.load_case()
        self.host = self.case["host"]

    def test_full_and_compact_keep_the_same_failure_at_its_source_line(self):
        full = rehearsal.rehearse(self.case, self.host, 6)
        small = rehearsal.rehearse(self.case, self.host, 3)
        self.assertEqual(small["profile_revision"], 3)
        self.assertEqual(small["proposed_model"], "review-alternate")
        self.assertIsNone(small["observed_model"])
        self.assertEqual(small["fuel"], {"would_reserve": 15, "measured": None, "cash_charge": None})
        a, b = (r["inputs"]["source.guide.exercise"] for r in (full, small))
        self.assertEqual(a["revision"], b["revision"])
        self.assertEqual((a["omitted_lines"], b["omitted_lines"]), (0, 3))
        self.assertEqual(b["lines"][-1], a["lines"][5])
        self.assertEqual(b["lines"][-1]["kind"], "failed_check")
        self.assertEqual([row["line"] for row in b["lines"]], [1, 2, 6])

    def test_fixture_only_accepts_the_release_guide_check_step(self):
        for key, value in (("step", "wait"), ("step", "release"), ("package", "./release-guide")):
            with self.subTest(key=key, value=value), self.assertRaises(preview.Diagnostic):
                rehearsal.rehearse({**self.case, key: value}, {**self.host, "role": "host"})

    def test_changed_declared_inputs_cannot_expose_the_full_case(self):
        graph = preview.load(rehearsal.ROOT / "release-guide", self.case["revision"])
        step = next(s for s in graph["steps"] if s["id"] == "check")
        for inputs in ([], ["source.release.id"], ["source.guide.exercise"]):
            step["inputs"] = inputs
            with self.subTest(inputs=inputs), patch.object(preview, "load", return_value=graph):
                with self.assertRaises(preview.Diagnostic):
                    rehearsal.rehearse(self.case, self.host)

    def test_malformed_evidence_anywhere_withholds_inputs(self):
        for row in ({"kind": "context", "text": "ok", "line": 40},
                    {"kind": "context", "text": "ok", "extra": 1},
                    {"kind": "context", "text": 7}, {"kind": "context"},
                    {"kind": [], "text": "ok"}, None):
            case = copy.deepcopy(self.case)
            case["exercise"][3] = row  # This row would be omitted from the compact view.
            with self.subTest(row=row):
                result = rehearsal.rehearse(case, self.host)
                self.assertEqual(result["reason"], "cannot_preserve_evidence")
                self.assertNotIn("inputs", result)

    def test_fuel_counts_require_nonnegative_integers(self):
        for field in ("available_fuel", "estimate_fuel"):
            for invalid in (-1, 1.5, True, "15", None, float("nan"), float("inf")):
                with self.subTest(field=field, invalid=invalid):
                    result = rehearsal.rehearse(self.case, {**self.host, field: invalid})
                    self.assertEqual(result["reason"], "invalid_fuel")
                    self.assertNotIn("fuel", result)
                    self.assertNotIn("inputs", result)
        zero = {**self.host, "available_fuel": 0, "estimate_fuel": 0}
        self.assertEqual(rehearsal.rehearse(self.case, zero)["fuel"]["would_reserve"], 0)

    def test_grant_loss_and_recipient_change_withhold_the_passage(self):
        self.assertEqual(rehearsal.rehearse(self.case, self.host)["status"], "preview")
        for change in ({"allowed_sources": ["source.release.id"]},
                       {"allowed_sources": "source.release.id-unused source.guide.exercise-unused"},
                       {"recipient": "other-session"},
                       {"role": "other-agent"}):
            with self.subTest(change=change):
                blocked = rehearsal.rehearse(self.case, {**self.host, **change})
                self.assertEqual(blocked["reason"], "recipient_or_source")
                self.assertNotIn("inputs", blocked)

    def test_no_candidate_or_budget_has_no_delivery_proposal(self):
        for change, reason in (({"available": []}, "no_eligible_candidate"),
                               ({"available_fuel": 14}, "insufficient_fuel")):
            blocked = rehearsal.rehearse(self.case, {**self.host, **change})
            self.assertEqual(blocked["reason"], reason)
            self.assertNotIn("inputs", blocked)

    def test_truncation_cannot_hide_a_failure_or_unknown_evidence(self):
        for kind in ("failed_check", "unknown"):
            c = copy.deepcopy(self.case)
            c["exercise"][0]["kind"] = kind
            self.assertEqual(rehearsal.rehearse(c, self.host, 1)["reason"], "cannot_preserve_evidence")

    def test_unavailable_revision_does_not_fall_back(self):
        with self.assertRaises(preview.Diagnostic):
            rehearsal.rehearse({**self.case, "revision": "0" * 64}, self.host)
