# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""A general app check or a single window cannot stand in for all three journeys."""

import json
from pathlib import Path

from helpers import ROOT, TempDirTest, run, write
from vapor_spec import platforms


class LiveSessionTests(TempDirTest):
    def test_window_journey_does_not_verify_menu_or_phone(self):
        rule = "session.live.window"
        journey = {"kind": "journey", "file": "walks.json", "key": "window"}
        product = self.make_product(
            ROOT, {"components": ["mac", "ios"], "evidence": {rule: [journey]}},
            {"window.swift": "// spec[verify " + rule + "]", "walks.json": '{"window": {}}'},
            ledger=False,
        )

        def states():
            code, output = run(["status", "--json"], product)
            self.assertEqual(code, 0, output)
            return {r["id"]: r["components"] for r in json.loads(output)["statements"]}

        rows = states()
        self.assertIn(rule, rows)
        self.assertEqual(rows[rule], {"mac": "verified"})
        self.assertEqual(rows["session.live.menu"], {"mac": "missing"})
        self.assertEqual(rows["session.live.phone"], {"ios": "missing"})
        write(product, "walks.json", '{"launch": {}}')
        self.assertEqual(states()[rule], {"mac": "missing"})

    def test_app_evidence_does_not_imply_session_controls(self):
        matrix = json.loads((Path(ROOT) / "platforms.json").read_text())
        # Restrict this negative control to proof of opening the app or menu.
        general = {"mac-surface", "mac-app", "ios-companion"}
        matrix["evidence"] = [p for p in matrix["evidence"] if p["id"] in general]
        self.assertEqual({p["id"] for p in matrix["evidence"]}, general)
        for feature, app in [("live-window", "desktop"), ("live-menu", "menu"), ("live-phone", "mobile")]:
            with self.subTest(feature=feature):
                targets = matrix["features"][app]["requested"]
                self.assertIn(feature, matrix["features"])
                self.assertLessEqual(set(targets), set(matrix["features"][feature]["requested"]))
                for target in targets:
                    self.assertIn("Requested", platforms.table(matrix, feature, target))
