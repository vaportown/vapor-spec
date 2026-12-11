"""Offline interop writer for the checked-in release-guide case. No host credentials or IO adapters."""
import hashlib
import json
import sqlite3


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


class FixtureLedger:
    def __init__(self, path, sources):
        self.sources = sources
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS revisions(
                seq INTEGER PRIMARY KEY, project TEXT, actor TEXT, producing_pass TEXT,
                ref TEXT, rev INTEGER, reported INTEGER, effective INTEGER, recorded INTEGER, body TEXT,
                UNIQUE(project,ref,rev));
            CREATE TABLE IF NOT EXISTS receipts(
                project TEXT, actor TEXT, operation TEXT, digest TEXT, seq INTEGER REFERENCES revisions(seq),
                PRIMARY KEY(project,actor,operation));
        """)

    def lineage(self, key, context):
        pins = []
        seen = set()
        while key is not None:
            source = self.sources.get(key)
            if (not source or source["project"] != context["project"]
                    or key not in context.get("read_sources", []) or key in seen):
                return None
            seen.add(key)
            pins.append([source[k] for k in ("ref", "revision", "locator")])
            key = source.get("parent")
        return pins

    def write(self, op, clock):
        ctx = op["context"]
        project, actor = ctx["project"], ctx["actor"]
        ref, expected, body = op["ref"], op["expected"], op["body"]
        # The fixture supplies the authenticated context outside the operation body.
        if clock >= ctx["grant_until"] or project != "guide":
            return "denied", None
        payload = body.copy()
        kind = ref.split("/")[0]
        if kind == "observation":
            lineage = self.lineage(body["source"], ctx)
            if not lineage:
                return "denied", None
            payload["lineage"] = lineage
            payload["method"] = self.sources[body["source"]]["mode"]
        elif kind == "claim":
            for edge in body["evidence"]:
                cite, rev = edge["ref"].split("#r")
                if not cite.startswith("observation/") or edge["relation"] not in ("supports", "challenges"):
                    return "denied", None
                row = self.db.execute(
                    "SELECT body FROM revisions WHERE project=? AND ref=? AND rev=?",
                    (project, cite, int(rev)),
                ).fetchone()
                if not row:
                    return "denied", None
                observation = json.loads(row[0])
                if self.lineage(observation["source"], ctx) != observation["lineage"]:
                    return "denied", None
        else:
            return "denied", None
        intent = {k: op[k] for k in ("ref", "expected", "effective", "reported", "body")}
        # A source alias can resolve to a new occurrence between commit and retry.
        # Bind the admitted lineage as part of the operation's original meaning.
        intent["body"] = payload
        digest = hashlib.sha256(canonical(intent).encode()).hexdigest()
        key = (project, actor, op["operation_id"])
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            old = self.db.execute(
                "SELECT digest,seq FROM receipts WHERE project=? AND actor=? AND operation=?", key
            ).fetchone()
            if old:
                return ("replayed", old[1]) if old[0] == digest else ("operation_conflict", None)
            previous = self.db.execute(
                "SELECT rev,actor FROM revisions WHERE project=? AND ref=? ORDER BY rev DESC LIMIT 1",
                (project, ref),
            ).fetchone()
            if previous and actor != previous[1]:
                return "denied", None
            if expected != (previous[0] if previous else 0):
                return "conflict", f"{ref}#r{previous[0]}" if previous else None
            seq = self.db.execute(
                "INSERT INTO revisions(project,actor,producing_pass,ref,rev,reported,effective,recorded,body) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (project, actor, ctx["producing_pass"], ref, expected + 1, op["reported"], op["effective"], clock, canonical(payload)),
            ).lastrowid
            self.db.execute("INSERT INTO receipts VALUES(?,?,?,?,?)", (*key, digest, seq))
            return "committed", seq

    def records(self):
        keys = ("seq", "project", "actor", "pass", "ref", "rev", "reported", "effective", "recorded", "body")
        result = []
        for row in self.db.execute("SELECT * FROM revisions ORDER BY seq"):
            record = dict(zip(keys, row))
            record["body"] = json.loads(record["body"])
            result.append(record)
        return result
