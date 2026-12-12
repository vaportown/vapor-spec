import copy
import sys
import unittest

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

    def test_grant_loss_and_recipient_change_withhold_the_passage(self):
        self.assertEqual(rehearsal.rehearse(self.case, self.host)["status"], "preview")
        for change in ({"allowed_sources": ["source.release.id"]}, {"recipient": "other-session"},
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
