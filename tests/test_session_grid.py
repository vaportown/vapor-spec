# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Check the answers for the invented Mac grid journey at each cutoff."""

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = json.loads((ROOT / "fixtures/session-grid/windows.json").read_text(encoding="utf-8"))


def replay(events, cutoff):
    main, ended, archive, latest = set(), set(), set(), {}
    for minute, session, change, *text in events:
        if minute > cutoff:
            break
        if change == "opened":
            main.add(session)
        elif change == "unarchived":
            archive.remove(session)
            main.add(session)
        elif session not in main:
            raise ValueError("update outside an open session")
        elif change == "finished":
            latest[session], = text
        elif change == "ended":
            ended.add(session)
        elif change == "closed-in-rex":
            main.remove(session)
        elif change == "archived":
            main.remove(session)
            archive.add(session)
        elif change not in {"request", "working", "close-unconfirmed"}:
            raise ValueError("unknown event")
    return main - ended, main & ended, archive, latest


class SessionGridTests(unittest.TestCase):
    def test_each_layout_can_read_the_same_prefix_without_future_results(self):
        events = SAMPLE["events"]
        minutes = [row[0] for row in events]
        self.assertEqual(minutes, sorted(minutes))
        for snapshot in SAMPLE["snapshots"]:
            with self.subTest(minute=snapshot["minute"]):
                active, recent, archive, latest = replay(events, snapshot["minute"])
                self.assertCountEqual(active, snapshot["active"])
                self.assertCountEqual(recent, snapshot["recent"])
                self.assertCountEqual(archive, snapshot["archive"])
                session, answer = snapshot["open"]
                self.assertIn(session, active | recent)
                self.assertEqual(latest[session], answer)

    def test_unconfirmed_close_stays_visible_and_unknown_updates_fail(self):
        events = SAMPLE["events"]
        self.assertIn("pdf", replay(events, 36)[0])
        self.assertNotIn("pdf", replay(events, 47)[0])
        with self.assertRaises(ValueError):
            replay([[0, "missing", "finished", "No matching session."]], 0)
