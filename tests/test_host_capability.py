"""Run the portable host capability cases against a small placement reference model."""
import itertools
import json
from pathlib import Path
import unittest

PACK = Path(__file__).resolve().parents[1] / "fixtures" / "host-capabilities" / "traces.json"


class Replica:
    def __init__(self, subject, record=None):
        self.subject = subject
        self.record = record

    def receive(self, record, host, issuer, audience, subject=None):
        if (host, issuer, audience) != (self.subject[0], self.subject[1], self.subject[-1]):
            return
        if subject is not None and subject != self.subject:
            return
        if self.record is None or record["revision"] > self.record["revision"]:
            self.record = record.copy()
        elif self.record["revision"] == record["revision"] and self.record != record:
            self.record = {"revision": record["revision"], "status": "conflict"}

    def inspect(self, now, may_discover):
        record = self.record
        if not may_discover or record is None or record["status"] == "withdrawn":
            return "hidden"
        if record["status"] == "conflict":
            return "unknown"
        if record["schema"] != 1 or not record["observed"] <= now < record["expires"]:
            return "unknown"
        return record["status"]


class HostCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = json.loads(PACK.read_text())

    def test_interchange_traces(self):
        self.assertEqual(self.pack["format"], 1)
        subject = self.pack["subject"]
        auth = subject[0], subject[1], subject[-1]
        for case in self.pack["cases"]:
            with self.subTest(case=case["name"]):
                replica = Replica(subject)
                for op, *args in case["steps"]:
                    if op in ("receive", "receive_as"):
                        key, *sender = args
                        replica.receive(self.pack["records"][key], *(sender or auth))
                    elif op == "receive_for":
                        key, other_subject = args
                        replica.receive(self.pack["records"][key], *auth, subject=other_subject)
                    elif op == "restart":
                        replica = Replica(subject, json.loads(json.dumps(replica.record)))
                    elif op == "inspect":
                        now, may_discover, expected = args
                        self.assertEqual(replica.inspect(now, may_discover), expected)
                    elif op == "use":
                        now, grant, host_rechecked, expected = args
                        admitted = grant and host_rechecked and replica.inspect(now, True) == "available"
                        self.assertEqual(admitted, expected)
                    else:
                        self.fail("unknown step " + op)

    def test_revocation_survives_reorder_and_duplicate_replay(self):
        for order in set(itertools.permutations(("first", "first", "revoked", "revoked"))):
            replica = Replica(self.pack["subject"])
            for key in order:
                replica.receive(self.pack["records"][key], "host-a", "browser", "project-a")
            self.assertEqual(replica.inspect(9, True), "hidden")
