# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import runpy
import unittest
from unittest import mock

from helpers import ROOT


class Coverage(unittest.TestCase):
    def setUp(self):
        module = runpy.run_path(str(Path(ROOT, "scripts", "mvp-coverage.py")))
        self.select = module["select"]
        self.main = module["main"]
        self.journeys = module["JOURNEYS"]
        self.index = json.loads(Path(ROOT, "index.json").read_text(encoding="utf-8"))
        self.states = {key: {app: "verified" for app in rule["applies"]}
                       for key, rule in self.index["statements"].items() if rule["status"] == "accepted"}
        self.rollup = {"statements": [{"id": name, "components": values} for name, values in self.states.items()]}

    def test_parallel_journeys_cover_the_entire_milestone_once(self):
        complete = self.select(self.index, self.rollup)
        work = [row for name in self.journeys for row in self.select(self.index, self.rollup, journey=name)]
        self.assertCountEqual(work, complete)
        controls = self.select(self.index, self.rollup, "mac", True, "controls")
        self.assertEqual({r["id"] for r in controls}, {"session.live.menu", "session.live.window"})
        self.assertEqual({r["journey"] for r in controls}, {"controls"})
        with self.assertRaisesRegex(ValueError, "No matching"):
            self.select(self.index, self.rollup, "ios", journey="unknown")

    def test_unassigned_or_ambiguous_rules_block_even_a_filtered_report(self):
        self.index["statements"]["new.live.menu"] = self.index["statements"]["session.live.menu"]
        with self.assertRaisesRegex(ValueError, "new.live.menu"):
            self.select(self.index, self.rollup, journey="notes")
        del self.index["statements"]["new.live.menu"]
        with mock.patch.dict(self.journeys, other=("session.live.menu",)):
            with self.assertRaisesRegex(ValueError, "session.live.menu"):
                self.select(self.index, self.rollup, journey="notes")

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

    def test_mac_chapter_replay_cannot_stand_in_for_iphone(self):
        self.rollup["repositories"] = [{"name": "apple", "components": ["mac", "ios", "ui", "trail-ui"]},
                                       {"name": "host", "components": ["tui", "core", "trail-ui"]}]
        rule = next(r for r in self.rollup["statements"] if r["id"] == "session.timeline.live-history")
        mac = "apple:Sources/VaporApp/SnapshotRenderer+Chapters.swift:82"
        terminal = "host:crates/vapor-tui/tests/session_journey.rs:318"
        rule["verify"] = [mac, terminal, "apple:Tests/VaporMacCoreTests/SessionSummaryTests.swift:375",
                          "host:ios/UITests/Details.swift:11", "apple:Sources/VaporIOSFake/Fixture.swift:11"]

        def markers():
            return {r["component"]: r["client_markers"] for r in self.select(self.index, self.rollup)
                    if r["id"] == rule["id"] and "client_markers" in r}

        self.assertEqual(markers(), {"mac": [mac], "ios": [], "tui": [terminal]})
        ios = "apple:ios/UITests/SessionDetails.swift:47"
        rule["verify"].append(ios)
        self.assertEqual(markers()["ios"], [ios])

    def test_shared_marker_stays_visible_without_promoting_client_coverage(self):
        self.rollup["repositories"] = [{"name": "app", "components": ["mac", "ios"]}]
        rule = next(r for r in self.rollup["statements"] if r["id"] == "session.live.freshness")
        rule["verify"] = ["app:Tests/VaporMacCoreTests/SessionSummaryTests.swift:18"]
        row = next(r for r in self.select(self.index, self.rollup, "ios", True) if r["id"] == rule["id"])
        self.assertEqual(row["state"], "verified")
        self.assertEqual(row["client_markers"], [])

    def test_command_keeps_rollup_state_and_checks_the_requested_client(self):
        self.rollup["repositories"] = [{"name": "apple", "components": ["mac", "ios"], "pin_drift": []}]
        for row in self.rollup["statements"]:
            row["verify"] = ["apple:Tests/VaporAppTests/Detail.swift:8"]

        def check(*options):
            output = io.StringIO()
            command = ["mvp-coverage.py", "--critical", "--component", "ios", "apple", *options]
            with mock.patch("sys.argv", command), mock.patch("subprocess.run") as run, redirect_stdout(output):
                run.return_value.stdout = json.dumps(self.rollup)
                return self.main(), output.getvalue()

        status, text = check("--require-verified")
        self.assertEqual(status, 0)
        self.assertIn("session.timeline.live-history\tios\tno client marker", text)
        status, report = check("--require-client-markers", "--json")
        self.assertEqual(status, 1)
        self.assertTrue(all(r["state"] == "verified" and r["client_markers"] == []
                            for r in json.loads(report)["coverage"]))
        for row in self.rollup["statements"]:
            row["verify"].append("apple:ios/UITests/Detail.swift:9")
        self.assertEqual(check("--require-client-markers")[0], 0)
        self.states["session.live.phone"]["ios"] = "missing"
        self.assertEqual(check("--require-client-markers")[0], 1)
        status, report = check("--journey", "controls", "--require-client-markers", "--json")
        self.assertEqual(status, 1)
        rows = json.loads(report)["coverage"]
        self.assertEqual([(row["id"], row["state"]) for row in rows], [("session.live.phone", "missing")])
        self.assertEqual(check("--journey", "history", "--require-client-markers")[0], 0)
