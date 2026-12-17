# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Keep the launch lookup usable in the spec and a pinned product checkout."""

import json
from pathlib import Path
import re

from helpers import ROOT, TempDirTest, run


class LaunchScope(TempDirTest):
    def setUp(self):
        super().setUp()
        self.rules = json.loads(Path(ROOT, "index.json").read_text(encoding="utf-8"))["statements"]
        self.scope = {}
        for name, rule in self.rules.items():
            notes = [n for n in rule["note"] if n.startswith("Milestone MVP")]
            if not notes:
                continue
            self.assertEqual(len(notes), 1, name)
            match = re.fullmatch(r"Milestone MVP(?: \(([a-z-]+)\))?", notes[0])
            self.assertIsNotNone(match, name)
            components = {match[1]} if match[1] else set(rule["applies"])
            self.assertLessEqual(components, set(rule["applies"]), name)
            self.scope[name] = components

    def test_lookup_returns_exactly_the_accepted_launch_rules_even_after_sync(self):
        for root in [ROOT, self.make_product(ROOT, ledger=False)]:
            code, output = run(["find", "Milestone MVP"], root)
            self.assertEqual(code, 0, output)
            self.assertEqual(set(re.findall(r"^spec\[([^\]]+)\]", output, re.M)), set(self.scope))
        for name, components in self.scope.items():
            self.assertEqual(self.rules[name]["status"], "accepted", name)
            self.assertFalse(components & {"windows", "linux", "android"}, name)
        for name, rule in self.rules.items():
            if rule["file"] == "behaviour/launch.md" and rule["status"] == "accepted":
                self.assertIn(name, self.scope)

    def test_clients_and_critical_summary_path(self):
        self.assertEqual(self.scope["platform.launch.mvp"], {"mac", "ios", "tui"})
        self.assertEqual(self.scope["session.live.window"], {"mac"})
        self.assertEqual(self.scope["session.live.menu"], {"mac"})
        self.assertEqual(self.scope["session.live.phone"], {"ios"})
        for name in ("session.live.freshness", "summary.turn.automatic", "summary.chapter.same-call",
                     "session.timeline.chapter-reader", "session.timeline.live-history"):
            self.assertIn(name, self.scope)
            self.assertTrue(self.rules[name]["critical"], name)

    def test_meeting_notes_cover_the_launch_clients_and_keep_proposals_separate(self):
        for name in ("app.panel.built-ins", "app.notes.transcribe", "app.notes.save", "app.notes.open"):
            self.assertLessEqual({"mac", "ios", "tui"}, self.scope[name], name)
        self.assertIn("core", self.scope["app.notes.save"])
        for name in ("compose.meeting.separate", "writing.meeting.recovery"):
            self.assertEqual(self.rules[name]["status"], "proposed")
            self.assertNotIn(name, self.scope)

    def test_mac_grid_uses_the_launch_rules_without_requiring_the_proposed_controls(self):
        for name in ("session.grid.semantic", "session.grid.keep-finished"):
            self.assertEqual(self.scope[name], {"mac"})
        for name in ("session.grid.recent", "session.grid.set-aside"):
            self.assertEqual(self.rules[name]["status"], "proposed")
            self.assertNotIn(name, self.scope)

    def test_old_placements_point_to_the_launch_replacements(self):
        replacements = {
            "field.panel.beside-session": "field.panel.above-title",
            "field.panel.three-columns": "field.panel.above-title",
            "field.panel.bottom-when-narrow": "field.panel.above-title",
            "files.preview.read-only-sheet": "files.preview.panel",
        }
        for old, new in replacements.items():
            self.assertEqual(self.rules[old]["status"], "retired")
            self.assertEqual(self.rules[old]["replaced-by"], new)
            self.assertIn(new, self.scope)
