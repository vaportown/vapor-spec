"""Replay the portable app examples without access to a person's records."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1] / "fixtures" / "shared-spaces"
KEYS = ("format", "id", "version", "name", "itemLabel", "query", "layout", "fields")
CONTROL = re.compile(r"[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028-\u202e\u2066-\u2069\ud800-\udfff]")


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for child in value.values() if isinstance(value, dict) else value:
            yield from strings(child)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key")
    return obj


def label(text, limit):
    return (isinstance(text, str) and 1 <= len(text) <= limit and not CONTROL.search(text)
            and not re.search(r"^[\s\ufeff]|[\s\ufeff]$", text))


def definition(raw):
    if len(raw) > 8192:
        return None
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    except ValueError:
        return None
    if not isinstance(obj, dict) or set(obj) != set(KEYS):
        return None
    fields = obj["fields"]
    if (obj["format"] == "vapor-app-v1" and obj["query"] == "items.list"
            and isinstance(obj["id"], str) and re.fullmatch("[a-z][a-z0-9-]{0,63}", obj["id"])
            and type(obj["version"]) is int and 1 <= obj["version"] <= 2147483647
            and label(obj["name"], 80) and label(obj["itemLabel"], 40)
            and obj["layout"] in ("list", "cards", "date", "tag", "author")
            and isinstance(fields, list) and all(f in ("note", "url", "date", "tag", "author") for f in fields)
            and len(fields) == len(set(fields))):
        return {key: obj[key] for key in KEYS}
    return None


def verify(message):
    tagged_key = message.get("publisher") or message["contributor"]
    tagged_sig = message["signature"]
    if not (isinstance(tagged_key, str) and isinstance(tagged_sig, str)):
        return False
    key_alg, sep1, key = tagged_key.partition(":")
    sig_alg, sep2, sig = tagged_sig.partition(":")
    if not (sep1 and sep2 and key_alg == sig_alg == "ed25519"
            and re.fullmatch("[0-9a-f]{64}", key)
            and re.fullmatch("[0-9a-f]{128}", sig)):
        return False
    body = {k: v for k, v in message.items() if k not in ("digest", "signature")}
    data = compact(body)
    if sha256(data).hexdigest() != message["digest"]:
        return False
    script = """
        const {verify} = require('node:crypto');
        const [key, signature] = process.argv.slice(1);
        const jwk = {kty:'OKP', crv:'Ed25519', x:Buffer.from(key, 'hex').toString('base64url')};
        const ok = verify(null, require('node:fs').readFileSync(0),
                          {key:jwk, format:'jwk'}, Buffer.from(signature, 'hex'));
        process.stdout.write(String(ok));
    """
    return subprocess.check_output(["node", "-e", script, key, sig], input=data) == b"true"


def accept_edit(release, proposal):
    app = release["definition"]
    base = dict(publisher=release["publisher"], id=app["id"], version=app["version"], digest=release["digest"])
    edits = proposal["edits"]
    if proposal["base"] != base or not set(edits) <= {"name", "itemLabel", "fields", "layout"}:
        return None
    if {**app, **edits} == app:
        return None
    return definition(compact({**app, **edits, "version": app["version"] + 1}))


def adopt(installation, offer, confirmed_digest):
    """Apply a verified offer only to the chosen installation."""
    current = installation["release"]
    if (offer["digest"] != confirmed_digest or offer["publisher"] != current["publisher"]
            or offer["definition"]["id"] != current["definition"]["id"]
            or offer["definition"]["version"] == current["definition"]["version"]):
        return installation
    return dict(installation, release=offer)


def bind(installation, space, choice):
    if choice != space["id"] or installation["reader"] not in space["members"]:
        return None
    if installation["source"] != choice and not installation["release"]["reusable"]:
        return None
    return dict(installation, source=choice)


def read_post(installation, space, post_id):
    if installation["source"] == space["id"] and installation["reader"] in space["members"]:
        return next((p for p in space["posts"] if p["id"] == post_id), None)


def publish(reader, space, draft, confirmation):
    preview = dict(space=space["id"], audience=space["members"], content={"title": draft["title"]})
    if reader not in space["members"] or preview != confirmation:
        return None
    post = dict(id="p" + str(len(space["posts"]) + 1), author=reader, **preview["content"])
    space["posts"].append(post)
    return post


class SharedSpaces(unittest.TestCase):
    def setUp(self):
        self.wire = (ROOT / "portable-app-v1.json").read_bytes()
        self.messages = json.loads(self.wire, object_pairs_hook=unique)
        self.release = self.messages["release"]
        self.proposal = self.messages["proposal"]
        self.update = self.messages["update"]
        self.cases = json.loads((ROOT / "collections.json").read_bytes())

    def test_portable_definition(self):
        app = self.release["definition"]
        wire = compact(app)
        self.assertEqual(definition(wire), app)
        self.assertEqual(definition(wire.ljust(8192)), app)
        self.assertIsNone(definition(wire.ljust(8193)))
        for before, after in self.cases["refuse"]:
            with self.subTest(replacement=after):
                self.assertEqual(wire.count(before.encode()), 1)
                self.assertIsNone(definition(wire.replace(before.encode(), after.encode())))

    def test_signed_bytes_and_private_inputs(self):
        self.assertEqual(set(self.messages), {"release", "proposal", "update"})
        for key, message in self.messages.items():
            with self.subTest(message=key):
                if key == "proposal":
                    self.assertEqual(list(message), ["format", "contributor", "base", "edits", "digest", "signature"])
                    self.assertEqual(message["format"], "vapor-app-proposal-v1")
                    self.assertEqual(message["edits"], {"layout": "author"})
                else:
                    self.assertEqual(list(message), ["format", "publisher", "definition", "reusable", "digest", "signature"])
                    self.assertEqual(message["format"], "vapor-app-release-v1")
                    self.assertEqual(tuple(message["definition"]), KEYS)
                    self.assertIs(message["reusable"], True)
                self.assertIn(compact(message), self.wire)
                self.assertTrue(verify(message))
        self.assertFalse(verify(dict(self.release, reusable=False)))
        self.assertFalse(verify(dict(self.proposal, signature=self.release["signature"])))
        self.assertFalse(verify(dict(self.release, signature=self.release["signature"].removeprefix("ed25519:"))))
        self.assertFalse(verify(dict(self.release, publisher=self.release["publisher"].removeprefix("ed25519:"))))
        # Check the literal bytes and the decoded values, including escaped strings.
        private = self.cases["personal"] + [self.cases["shared"]["original"], self.cases["shared"]["starter"]]
        for marker in strings(private):
            self.assertNotIn(marker.encode(), self.wire)
            self.assertNotIn(marker.encode(), compact(self.messages))

    def test_two_independent_installations(self):
        self.assertEqual(self.release["publisher"], self.update["publisher"])
        self.assertNotEqual(self.release["publisher"], self.proposal["contributor"])
        candidate = accept_edit(self.release, self.proposal)
        self.assertEqual(candidate, self.update["definition"])
        self.assertIsNone(accept_edit(self.update, self.proposal))
        self.assertIsNone(accept_edit(self.release, dict(self.proposal, edits={"layout": "list"})))
        first, second = [dict(deepcopy(local), release=self.release) for local in self.cases["personal"]]
        self.assertNotEqual(first["source"], second["source"])
        self.assertNotEqual(first["records"], second["records"])
        self.assertEqual(adopt(second, self.update, None), second)
        self.assertEqual(adopt(second, self.update, self.release["digest"]), second)
        second = adopt(second, self.update, self.update["digest"])
        first, second = json.loads(compact([first, second]))
        self.assertEqual(first.pop("release")["definition"]["layout"], "list")
        self.assertEqual(second.pop("release")["definition"]["layout"], "author")
        self.assertEqual([first, second], self.cases["personal"])

    def test_fresh_binding_and_current_access(self):
        case = self.cases["shared"]
        original, reader = case["original"], case["creator"]
        copy = dict(id=case["starter"]["id"], shape=original["shape"], members=[reader], invitations=[], posts=[])
        self.assertNotEqual(copy["id"], original["id"])
        self.assertEqual(copy, case["starter"])
        draft = self.cases["personal"][1]["records"][0]
        confirmation = case["preview"]
        self.assertIsNone(publish(reader, original, draft, confirmation))
        self.assertIsNone(publish(reader, copy, dict(draft, title="Changed"), confirmation))
        copy["members"].append("reader-c")
        self.assertIsNone(publish(reader, copy, draft, confirmation))
        copy["members"].remove("reader-c")
        self.assertEqual(publish(reader, copy, draft, confirmation), case["expectedPost"])
        draft["title"] = "Private correction"
        original_app = dict(reader=reader, source=original["id"], release=self.release)
        self.assertIsNone(read_post(original_app, copy, "p1"))
        self.assertIsNone(bind(original_app, copy, None))
        self.assertIsNone(bind(original_app, copy, original["id"]))
        restricted = dict(original_app, release=dict(self.release, reusable=False))
        self.assertIsNone(bind(restricted, copy, copy["id"]))
        self.assertIsNone(bind(dict(original_app, reader="reader-a"), copy, copy["id"]))
        second_app = bind(original_app, copy, copy["id"])
        self.assertEqual(read_post(second_app, copy, "p1"), case["expectedPost"])
        self.assertEqual(read_post(original_app, original, "p1"), original["posts"][0])
        self.assertIsNone(read_post(dict(second_app, reader="reader-a"), copy, "p1"))
        original["members"].remove(reader)
        self.assertIsNone(read_post(original_app, original, "p1"))
        self.assertEqual(read_post(second_app, copy, "p1"), case["expectedPost"])
