"""Check the Field revision stream against an independent reader and frozen answers."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "field-memory"
spec = importlib.util.spec_from_file_location("field_ledger", ROOT / "ledger.py")
ledger = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ledger)


class FieldMemory(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads((ROOT / "release-guide.json").read_text())
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "history.sqlite"
        for tick, op in enumerate(self.fixture["operations"], 1):
            if tick <= 2:
                if tick == 2:
                    self.writer.db.close()
                self.writer = ledger.FixtureLedger(path, self.fixture["sources"])
            with self.subTest(operation=op["operation_id"]):
                self.assertEqual(
                    self.writer.write(op, 20 + tick),
                    (op["result"], op.get("current", op["receipt_seq"])),
                )
        self.addCleanup(self.writer.db.close)

    def answers(self, *queries):
        payload = {k: self.fixture[k] for k in ("sources", "profiles")}
        payload.update(records=self.writer.records(), queries=queries)
        result = subprocess.run(
            ["node", str(ROOT / "answer.mjs")], input=json.dumps(payload),
            text=True, capture_output=True, check=True,
        )
        return json.loads(result.stdout)

    def test_release_guide(self):
        cases = self.fixture["cases"]
        answers = self.answers(*(case["query"] for case in cases))
        self.assertEqual(len(answers), len(cases))
        for case, answer in zip(cases, answers):
            with self.subTest(case=case["label"]):
                self.assertEqual(answer, case["expected"])

    def test_commit_and_retry(self):
        op = copy.deepcopy(self.fixture["operations"][0])
        self.assertEqual(self.writer.write(op, op["context"]["grant_until"]), ("denied", None))
        op["effective"] = 3
        self.assertEqual(self.writer.write(op, 70), ("operation_conflict", None))

        records = self.writer.records()
        count = sum(op["result"] == "committed" for op in self.fixture["operations"])
        self.assertEqual(len(records), count)
        self.assertEqual(self.writer.db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0], count)
        self.assertTrue(any(r["effective"] is None and r["reported"] is None for r in records))
        first, summary = records[:2]
        self.assertEqual(
            (first["actor"], first["recorded"], first["pass"]),
            ("linux-reviewer", 21, "mission/check-guide#pass-linux-reviewer"),
        )
        self.assertNotEqual(first["actor"], summary["actor"])
        self.assertNotEqual(first["body"]["lineage"][0], summary["body"]["lineage"][0])
        self.assertEqual(first["body"]["lineage"][-1], summary["body"]["lineage"][-1])

    def test_source_change_and_restriction(self):
        query = self.fixture["cases"][2]["query"]
        send = next(c["query"] for c in self.fixture["cases"] if c["query"].get("sendTo") and c["expected"]["assertions"])
        unknown = {"state": "unknown", "assertions": []}
        profile = self.fixture["profiles"][query["reader"]]
        profile["send"][0]["locator"] = "different occurrence"
        self.assertEqual(self.answers(send, query), [unknown, self.fixture["cases"][2]["expected"]])

        sources = self.fixture["sources"]
        for field, value in (("revision", "changed"), ("project", "another"), ("locator", "different occurrence")):
            saved = sources["linux-run"][field]
            sources["linux-run"][field] = value
            self.assertEqual(self.answers(query), [unknown])
            sources["linux-run"][field] = saved
        # The summary now points through an extra intermediary. The old prefix
        # and root both exist, but this is a different lineage.
        sources["intermediate"] = dict(sources["linux-summary"], ref="trail/intermediate")
        sources["linux-summary"]["parent"] = "intermediate"
        self.assertEqual(self.answers(query), [unknown])
        sources["intermediate"]["parent"] = "linux-summary"
        op = self.fixture["operations"][2]
        self.assertEqual(self.writer.write(op, 60), ("denied", None))

    def test_lost_ack_after_source_replacement(self):
        op = self.fixture["operations"][0]
        self.fixture["sources"]["linux-run"]["revision"] = "new-revision"
        self.assertEqual(self.writer.write(op, 60), ("operation_conflict", None))

    def test_current_writer_access(self):
        op = copy.deepcopy(self.fixture["operations"][4])
        op["context"]["read_sources"].remove("linux-run")
        self.assertEqual(self.writer.write(op, 60), ("denied", None))
        op = copy.deepcopy(self.fixture["operations"][8])
        op["context"]["actor"] = "unrelated-author"
        self.assertEqual(self.writer.write(op, 60), ("denied", None))
