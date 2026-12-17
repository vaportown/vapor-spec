# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

import json
from pathlib import Path
import runpy
import unittest

from helpers import ROOT


class Coverage(unittest.TestCase):
    def setUp(self):
        self.select = runpy.run_path(str(Path(ROOT, "scripts", "mvp-coverage.py")))["select"]
        self.index = json.loads(Path(ROOT, "index.json").read_text(encoding="utf-8"))
        self.states = {key: {app: "verified" for app in rule["applies"]}
                       for key, rule in self.index["statements"].items() if rule["status"] == "accepted"}
        self.rollup = {"statements": [{"id": name, "components": values} for name, values in self.states.items()]}

    def test_deferred_desktops_and_android_do_not_count(self):
        self.states["session.live.window"]["windows"] = "unpinned"
        self.states["session.live.phone"]["android"] = "missing"
        rows = self.select(self.index, self.rollup)
        self.assertTrue(all(row["state"] == "verified" for row in rows))
        self.assertFalse({"windows", "linux", "android"} & {row["component"] for row in rows})
        self.assertIn("tui", {row["component"] for row in rows})

    def test_a_mac_marker_does_not_fill_a_gap_on_another_component(self):
        self.states["ui.focus.navigation"].update(ios="implemented", tui="missing")
        self.states["app.music.project"]["music"] = "unpinned"
        rows = self.select(self.index, self.rollup)
        self.assertEqual({(row["component"], row["state"]) for row in rows if row["state"] != "verified"},
                         {("ios", "implemented"), ("tui", "missing"), ("music", "unpinned")})
        critical = self.select(self.index, self.rollup, "core", True)
        self.assertIn("summary.turn.automatic", {row["id"] for row in critical})
        self.assertTrue(all(row["component"] == "core" and row["critical"] for row in critical))

    def test_incomplete_and_empty_results_fail_closed(self):
        with self.assertRaises(ValueError):
            self.select(self.index, self.rollup, "unknown")
        del self.states["session.live.menu"]["mac"]
        with self.assertRaisesRegex(ValueError, "session.live.menu"):
            self.select(self.index, self.rollup)
