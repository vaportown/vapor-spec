"""Evaluate the portable discovery and use cases against separate replica and host inputs."""
import itertools
import json
from pathlib import Path
import unittest

PACK = Path(__file__).resolve().parents[1] / "fixtures" / "host-capabilities" / "traces.json"


def disposition(record, kind, now):
    if record is None or record["status"] == "withdrawn":
        return "hidden"
    if record["status"] == "conflict" or record["schema"] != kind["schema"]:
        return "unknown"
    if not record["observed"] <= now < record["expires"] <= record["observed"] + kind["maxAge"]:
        return "unknown"
    return record["status"]


class Replica:
    def __init__(self, pack, records=None):
        self.pack = pack
        self.records = records or {}

    def receive(self, record, host, issuer, audience):
        ref = record["subject"]
        subject = self.pack["subjects"][ref]
        kind = self.pack["kinds"][subject["kind"]]
        if (host, issuer, audience) != (subject["host"], subject["issuer"], subject["audience"]):
            return
        if kind["issuer"] != issuer:
            return
        prior = self.records.get(ref)
        if prior is None or record["revision"] > prior["revision"]:
            self.records[ref] = record.copy()
        elif record["revision"] == prior["revision"] and record != prior:
            self.records[ref] = {"revision": record["revision"], "status": "conflict"}

    def inspect(self, ref, now, may_discover):
        if not may_discover:
            return "hidden"
        kind = self.pack["kinds"][self.pack["subjects"][ref]["kind"]]
        return disposition(self.records.get(ref), kind, now)


def admit(pack, caller, requested_ref, now, grant_ref, fresh_host_fact):
    grant = pack["grants"].get(grant_ref)
    if grant != {"caller": caller, "subject": requested_ref} or fresh_host_fact is None:
        return False
    subject = pack["subjects"][requested_ref]
    kind = pack["kinds"][subject["kind"]]
    fact = pack["records"][fresh_host_fact]
    return (kind["issuer"] == subject["issuer"] and fact["subject"] == requested_ref
            and disposition(fact, kind, now) == "available")


class HostCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = json.loads(PACK.read_text())

    def test_interchange_traces(self):
        self.assertEqual(self.pack["format"], 1)
        for case in self.pack["cases"]:
            with self.subTest(case=case["name"]):
                replica = Replica(self.pack)
                for op, *args in case["steps"]:
                    if op.startswith("receive"):
                        record = self.pack["records"][args[0]].copy()
                        if op == "receive_for":
                            record["subject"] = args[1]
                        sender = args[1:] if op == "receive_as" else ["host-a", "browser", "project-a"]
                        replica.receive(record, *sender)
                    elif op == "restart":
                        replica = Replica(self.pack, json.loads(json.dumps(replica.records)))
                    elif op in ("inspect", "inspect_subject"):
                        ref, now, may_discover, expected = args if op == "inspect_subject" else ["profile", *args]
                        self.assertEqual(replica.inspect(ref, now, may_discover), expected)
                    elif op == "use":
                        now, grant, fresh_host_fact, expected = args
                        self.assertEqual(admit(self.pack, "session-a", "profile", now, grant, fresh_host_fact), expected)
                    else:
                        self.fail("unknown step " + op)

    def test_revocation_survives_reorder_and_duplicate_replay(self):
        for order in set(itertools.permutations(("first", "first", "revoked", "revoked"))):
            replica = Replica(self.pack)
            for key in order:
                replica.receive(self.pack["records"][key], "host-a", "browser", "project-a")
            self.assertEqual(replica.inspect("profile", 9, True), "hidden")
