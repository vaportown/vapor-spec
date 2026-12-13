# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Check the product examples against the index that readers pin."""

import json
import re
from pathlib import Path

from helpers import ROOT, TempDirTest, run, write


class ProductExamples(TempDirTest):
    def test_readme_reference_fails_then_passes_alone(self):
        text = Path(ROOT, "README.md").read_text(encoding="utf-8")
        examples = re.findall(r"`(spec\[ref trail\.identity\.one-per-session(?:\+\d+)?\])`", text)
        self.assertEqual(len(examples), 2)
        product = self.make_product(ROOT, files={"example.md": examples[0] + "\n"})
        code, report = self.check_json(product)
        self.assertEqual(code, 1, report)
        self.assertEqual([item["gate"] for item in report["errors"]], ["2"])
        write(product, "example.md", examples[1] + "\n")
        code, report = self.check_json(product)
        self.assertEqual(code, 0, report["errors"])

    def test_format_configuration_and_ledger_agree(self):
        text = Path(ROOT, "FORMAT.md").read_text(encoding="utf-8")

        def example(name):
            section = text.split("## `.spec/" + name + "`\n", 1)[1].split("\n## ", 1)[0]
            block = re.search(r"^```json\n(.*?)\n```$", section, re.MULTILINE | re.DOTALL)
            self.assertIsNotNone(block, name)
            return json.loads(block.group(1))

        product = self.make_product(ROOT, repo=example("repo.json"), ledger=False, files={
            "crates/vapor-proto/tests/fixtures/v1.json": '{"account":"example"}',
            "specs/layout.md": "spec[verify ui.navigation.compact-detail]\n",
            "vlint.journeys.json": '{"journeys":{"find-session":{}}}',
        })

        def state():
            code, output = run(["status", "--json"], product)
            self.assertEqual(code, 0, output)
            rows = json.loads(output)["statements"]
            return next(r["components"] for r in rows if r["id"] == "ui.navigation.compact-detail")

        self.assertEqual(state(), {"ui": "verified"})
        code, output = run(["ledger", "--init"], product)
        self.assertEqual(code, 0, output)
        ledger = Path(product, ".spec/ledger.json").read_text(encoding="utf-8")
        self.assertEqual(json.loads(ledger), example("ledger.json"))
        code, report = self.check_json(product)
        self.assertEqual(code, 0, report["errors"])
        self.assertEqual(report["summary"]["names"]["account"]["excepted"], 1)

        write(product, "vlint.journeys.json", '{"journeys":{}}')
        code, report = self.check_json(product)
        self.assertEqual(state(), {"ui": "missing"})
        self.assertEqual(code, 1)
        self.assertEqual(sorted(item["gate"] for item in report["errors"]), ["5", "6"])
