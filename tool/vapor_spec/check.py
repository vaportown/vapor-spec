# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Gates for a product repository, the ledger, and sync."""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from .index import load_index_file, render, validate_index
from .parse import EVIDENCE_KINDS, ID_RE
from .problems import Fatal, Problem, json_line
from .scan import Glob, NameRule, Scanner, ScanResult, added_lines, bad_pattern, list_files, select
from .words import suggest

SPEC_DIR = ".spec"
INDEX = ".spec/index.json"
LOCK = ".spec/lock.json"
REPO = ".spec/repo.json"
LEDGER = ".spec/ledger.json"

REPO_KEYS = ("components", "scan", "exceptions", "evidence")
SCAN_KEYS = ("include", "exclude")
EXCEPTION_KEYS = ("name", "path", "reason")
POINTER_KEYS = ("kind", "file", "key")
LEDGER_KEYS = ("names", "verified")
LOCK_KEYS = ("commit", "date", "sha256")
COMMIT_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def is_product_repository(root: str) -> bool:
    return os.path.isdir(os.path.join(root, SPEC_DIR))


def _read_bytes(root: str, rel: str, fix: str) -> bytes:
    try:
        with open(os.path.join(root, rel), "rb") as f:
            return f.read()
    except FileNotFoundError:
        raise Fatal(Problem(rel, 1, "%s is missing" % rel, fix, malformed=True))
    except OSError as err:
        raise Fatal(Problem(rel, 1, "cannot read %s: %s" % (rel, err.strerror or err),
                            "make %s a readable file" % rel, malformed=True))


def _parse_json(rel: str, raw: bytes):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as err:
        raise Fatal(Problem(rel, raw[:err.start].count(b"\n") + 1, "byte 0x%02x is not UTF-8" % raw[err.start],
                            "save %s as UTF-8" % rel, malformed=True))
    try:
        return text, json.loads(text)
    except ValueError as err:
        raise Fatal(Problem(rel, getattr(err, "lineno", 1), "not valid JSON: %s" % err,
                            "fix the JSON syntax", malformed=True))
    except RecursionError:
        raise Fatal(Problem(rel, 1, "nests too deeply to read", "fix the JSON structure", malformed=True))


def _read_json(root: str, rel: str, fix: str):
    return _parse_json(rel, _read_bytes(root, rel, fix))


def plural(count: int, word: str) -> str:
    return "%d %s%s" % (count, word, "" if count == 1 else "s")


# ---- .spec/repo.json --------------------------------------------------------

@dataclass
class Pointer:
    statement: str
    kind: str
    file: str
    key: Optional[str]
    line: int


@dataclass
class RepoConfig:
    text: str = ""
    components: List[str] = field(default_factory=list)
    include: Optional[List[str]] = None
    exclude: List[str] = field(default_factory=list)
    exceptions: List[tuple] = field(default_factory=list)  # (name, Glob)
    exception_lines: List[int] = field(default_factory=list)
    evidence: Dict[str, List[Pointer]] = field(default_factory=dict)


def _string_list(value) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def load_repo(root: str, index: dict):
    """Read .spec/repo.json. Wrong types exit 2; unknown keys and the rest are gate 7."""
    text, data = _read_json(root, REPO, "create .spec/repo.json with the components this repository implements")
    problems = []
    cfg = RepoConfig(text=text)

    def gate(needle, message, fix):
        problems.append(Problem(REPO, json_line(text, needle), message, fix, gate="7"))

    def malformed(needle, message, fix):
        raise Fatal(Problem(REPO, json_line(text, needle), message, fix, malformed=True))

    if not isinstance(data, dict):
        malformed("", "top level is not an object", 'write {"components": [...]}')
    for key in data:
        if key not in REPO_KEYS:
            gate(key, "unknown key \"%s\" in .spec/repo.json" % key, "use only: %s" % ", ".join(REPO_KEYS))
    comps = data.get("components")
    if comps is None:
        gate("", "'components' is missing", 'add "components": [...] with the components this repository implements')
        comps = []
    elif not _string_list(comps):
        malformed("components", "'components' is not a list of strings", 'write "components": ["core"]')
    known = index["components"]
    for c in comps:
        if c not in known:
            gate(c, "unknown component \"%s\"" % c, "use components from the pinned spec: %s" % ", ".join(sorted(known)))
    cfg.components = list(comps)
    scan = data.get("scan", {})
    if not isinstance(scan, dict):
        malformed("scan", "'scan' is not an object", 'write "scan": {"include": [...], "exclude": [...]}')
    for key in scan:
        if key not in SCAN_KEYS:
            gate(key, "unknown key \"%s\" in scan" % key, "use only: include, exclude")
    for key in SCAN_KEYS:
        if key in scan:
            if not _string_list(scan[key]):
                malformed(key, "scan.%s is not a list of strings" % key, 'write "%s": ["path", "glob/**"]' % key)
            for pattern in scan[key]:
                why = bad_pattern(pattern)
                if why:
                    gate(pattern, "scan.%s pattern \"%s\" %s" % (key, pattern, why), "use a path relative to the repository root")
    if "include" in scan:
        cfg.include = [p for p in scan["include"] if not bad_pattern(p)]
    cfg.exclude = [p for p in scan.get("exclude", []) if not bad_pattern(p)]
    retired = retired_names(index)
    exceptions = data.get("exceptions", [])
    if not isinstance(exceptions, list) or not all(isinstance(e, dict) for e in exceptions):
        malformed("exceptions", "'exceptions' is not a list of objects", 'write "exceptions": [{"name": ..., "path": ..., "reason": ...}]')
    for entry in exceptions:
        anchor = entry.get("path") if isinstance(entry.get("path"), str) else "exceptions"
        for key in entry:
            if key not in EXCEPTION_KEYS:
                gate(anchor, "unknown key \"%s\" in an exception" % key, "use only: name, path, reason")
        name, path, reason = entry.get("name"), entry.get("path"), entry.get("reason")
        if not isinstance(name, str) or name not in retired:
            gate(anchor, "exception names %s, which is not a retired name of a ruled term" % (
                '"%s"' % name if isinstance(name, str) else "no name"),
                 "use one of: %s" % (", ".join(sorted(retired)) or "no retired names exist"))
        if not isinstance(path, str) or bad_pattern(path):
            gate(anchor, "exception path \"%s\" %s" % (path, bad_pattern(path) if isinstance(path, str) else "is not a string"),
                 "use a path or glob relative to the repository root")
        if not isinstance(reason, str) or not reason.strip():
            gate(anchor, "exception for %s at %s has no reason" % (
                '"%s"' % name if isinstance(name, str) else "no name", '"%s"' % path if isinstance(path, str) else "no path"),
                 'add "reason": "why this use of the old name stays"')
        if isinstance(name, str) and isinstance(path, str) and not bad_pattern(path):
            cfg.exceptions.append((name, Glob(path)))
            cfg.exception_lines.append(json_line(text, path))
    evidence = data.get("evidence", {})
    if not isinstance(evidence, dict):
        malformed("evidence", "'evidence' is not an object", 'write "evidence": {"statement.id": [{"kind": ..., "file": ...}]}')
    statements = index["statements"]
    for sid, pointers in evidence.items():
        line = json_line(text, sid)
        if not isinstance(pointers, list) or not all(isinstance(p, dict) for p in pointers):
            malformed(sid, "evidence for %s is not a list of objects" % sid, 'write [{"kind": "budget", "file": "budgets.json", "key": "..."}]')
        stmt = statements.get(sid)
        if stmt is None:
            new = renamed_to(index, sid)
            if new:
                gate(sid, "evidence key %s was renamed to %s" % (sid, new), "rename the key to %s" % new)
            else:
                gate(sid, "evidence key %s is not a statement in the pinned spec" % sid,
                     "use an id from vapor-spec find, or remove the entry")
            continue
        for p in pointers:
            for key in p:
                if key not in POINTER_KEYS:
                    gate(sid, "unknown key \"%s\" in an evidence pointer for %s" % (key, sid), "use only: kind, file, key")
            kind, file, key = p.get("kind"), p.get("file"), p.get("key")
            if kind not in EVIDENCE_KINDS:
                gate(sid, "evidence pointer for %s has unknown kind \"%s\"" % (sid, kind), "use one of: %s" % ", ".join(EVIDENCE_KINDS))
            elif kind not in stmt["evidence"]:
                gate(sid, "evidence pointer for %s has kind \"%s\", which the statement does not require" % (sid, kind),
                     "use one of the statement's kinds: %s" % ", ".join(stmt["evidence"]))
            if not isinstance(file, str) or bad_pattern(file):
                gate(sid, "evidence pointer for %s has file \"%s\", which is not a relative path" % (sid, file),
                     "name a file relative to the repository root")
                continue
            if key is not None and not isinstance(key, str):
                malformed(sid, "evidence key for %s is not a string" % sid, 'write "key": "name"')
            if file.endswith(".json") and not key:
                gate(sid, "evidence pointer for %s names the JSON file %s with no key" % (sid, file),
                     'add "key": the key in %s that holds the evidence' % file)
            if key and not file.endswith(".json"):
                gate(sid, "evidence pointer for %s gives a key for %s, which is not a JSON file" % (sid, file),
                     "remove the key, or point at a JSON file")
            cfg.evidence.setdefault(sid, []).append(Pointer(sid, kind, file, key, line))
    return cfg, problems


def retired_names(index: dict) -> Dict[str, dict]:
    """{retired name: term entry with its name} for every ruled term."""
    out = {}
    for name, term in index["terms"].items():
        if term["status"] != "ruled":
            continue
        for old in term["was"]:
            out[old] = dict(term, name=name)
    return out


def renamed_to(index: dict, old: str) -> Optional[str]:
    for sid, stmt in index["statements"].items():
        if old in stmt["was"]:
            return sid
    return None


def name_rules(index: dict) -> List[NameRule]:
    rules = []
    for old, term in sorted(retired_names(index).items()):
        patterns = []
        for p in term["ignore"]:
            try:
                patterns.append(re.compile(p))
            except re.error as err:
                raise Fatal(Problem(INDEX, 1, "ignore pattern \"%s\" of term[%s] does not compile here: %s" % (p, term["name"], err),
                                    "fix the pattern in the spec repository and sync again", malformed=True))
        rules.append(NameRule(old, term["name"], term["since"], term["kept"], patterns))
    return rules


def synonyms(index: dict):
    return [(name, phrase) for name, term in sorted(index["terms"].items()) for phrase in term["never"]]


# ---- .spec/ledger.json ------------------------------------------------------

def load_ledger(root: str, index: dict):
    text, data = _read_json(root, LEDGER, "run vapor-spec ledger --init")
    problems = []
    if not isinstance(data, dict):
        raise Fatal(Problem(LEDGER, 1, "top level is not an object", 'write {"names": {}, "verified": []}', malformed=True))
    for key in data:
        if key not in LEDGER_KEYS:
            problems.append(Problem(LEDGER, json_line(text, key), "unknown key \"%s\" in .spec/ledger.json" % key,
                                    "use only: names, verified", gate="7"))
    names = data.get("names", {})
    verified = data.get("verified", [])
    if not isinstance(names, dict) or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in names.values()):
        raise Fatal(Problem(LEDGER, json_line(text, "names"), "'names' is not an object of counts of zero or more",
                            'write "names": {"word": 12}', malformed=True))
    if not _string_list(verified):
        raise Fatal(Problem(LEDGER, json_line(text, "verified"), "'verified' is not a list of statement ids",
                            'write "verified": ["statement.id"]', malformed=True))
    retired = retired_names(index)
    for name in names:
        if name not in retired:
            problems.append(Problem(
                LEDGER, json_line(text, name), "ledger counts \"%s\", which is not a retired name of a ruled term in the pinned spec" % name,
                "check that .spec/index.json is the index built at the commit in .spec/lock.json "
                "(vapor-spec sync INDEX_JSON --commit SHA); remove the entry only when that spec no longer retires \"%s\"" % name,
                gate="7"))
    for sid in verified:
        if sid not in index["statements"]:
            new = renamed_to(index, sid)
            if new:
                problems.append(Problem(LEDGER, json_line(text, sid), "verified statement %s was renamed to %s" % (sid, new),
                                        "replace %s with %s in the verified list" % (sid, new), gate="7"))
            else:
                problems.append(Problem(LEDGER, json_line(text, sid), "verified list holds %s, which is not in the pinned spec" % sid,
                                        "remove it from the verified list", gate="7"))
    return text, {"names": dict(names), "verified": list(verified)}, problems


def write_ledger(root: str, ledger: dict) -> None:
    data = {"names": dict(sorted(ledger["names"].items())), "verified": sorted(set(ledger["verified"]))}
    with open(os.path.join(root, LEDGER), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, indent=2, sort_keys=True) + "\n")


# ---- Lock and sync ----------------------------------------------------------

def read_lock(root: str) -> dict:
    _, data = _read_json(root, LOCK, "run vapor-spec sync INDEX_JSON --commit SHA")
    if not isinstance(data, dict):
        raise Fatal(Problem(LOCK, 1, "top level is not an object", "run vapor-spec sync again", malformed=True))
    if set(data) != set(LOCK_KEYS) or not all(isinstance(data[k], str) for k in LOCK_KEYS):
        raise Fatal(Problem(LOCK, 1, "lock must hold exactly the strings commit, date, and sha256",
                            "run vapor-spec sync again", malformed=True))
    return data


def check_lock(root: str):
    """Gate 1. Returns (problems, lock)."""
    lock = read_lock(root)
    raw = _read_bytes(root, INDEX, "run vapor-spec sync INDEX_JSON --commit SHA")
    actual = hashlib.sha256(raw).hexdigest()
    if actual != lock["sha256"]:
        return [Problem(INDEX, 1, ".spec/index.json does not match the hash in .spec/lock.json",
                        "restore .spec/index.json from spec commit %s, or run vapor-spec sync with the index you mean to pin" % lock["commit"],
                        detail="lock: %s, file: %s" % (lock["sha256"][:12], actual[:12]), gate="1")], lock
    # vapor-spec build writes one exact form. Any other form was written by hand.
    try:
        canonical = render(json.loads(raw.decode("utf-8"))).encode("utf-8") == raw
    except (ValueError, UnicodeDecodeError, RecursionError):
        canonical = True  # load_index_file reports the syntax error
    if not canonical:
        return [Problem(INDEX, 1, ".spec/index.json is not in the form vapor-spec build writes",
                        "restore .spec/index.json from spec commit %s, or run vapor-spec sync with the built index.json" % lock["commit"],
                        gate="1")], lock
    return [], lock


def require_lock(root: str) -> dict:
    """Stop with exit 2 unless gate 1 passes. For commands that trust the pinned index."""
    problems, lock = check_lock(root)
    if problems:
        raise Fatal([Problem(p.file, p.line, p.message, p.fix, p.detail, p.gate, malformed=True) for p in problems])
    return lock


def sync(root: str, index_path: str, commit: str, today: Optional[str] = None, label: str = "") -> str:
    if not COMMIT_RE.match(commit):
        raise Fatal(Problem("<command line>", 1, "commit \"%s\" is not a full lowercase commit SHA" % commit,
                            "pass the 40- or 64-character SHA, for example from git rev-parse HEAD", malformed=True))
    raw, _ = load_index_file(index_path, label or index_path)
    os.makedirs(os.path.join(root, SPEC_DIR), exist_ok=True)
    with open(os.path.join(root, INDEX), "wb") as f:
        f.write(raw)
    lock = {
        "commit": commit,
        "date": today or datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    with open(os.path.join(root, LOCK), "w", encoding="utf-8") as f:
        f.write(json.dumps(lock, indent=2, sort_keys=True) + "\n")
    return lock["sha256"]


# ---- Evidence ---------------------------------------------------------------

def _has_key(data, key: str) -> bool:
    stack = [data]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            if key in item:
                return True
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return False


def resolve(root: str, pointer: Pointer, cache: dict) -> str:
    """'' when the pointer resolves, else the reason."""
    full = os.path.join(root, pointer.file)
    if not os.path.lexists(full):
        return "file %s does not exist" % pointer.file
    real_root = os.path.realpath(root)
    real = os.path.realpath(full)
    if real != real_root and not real.startswith(real_root.rstrip(os.sep) + os.sep):
        return "%s leads outside the repository" % pointer.file
    if not os.path.isfile(full):
        return "%s is not a file" % pointer.file
    if not pointer.key:
        return ""
    if pointer.file not in cache:
        try:
            with open(full, "r", encoding="utf-8") as f:
                cache[pointer.file] = json.load(f)
        except (ValueError, OSError, UnicodeDecodeError):
            cache[pointer.file] = _Unreadable
        except RecursionError:
            cache[pointer.file] = _TooDeep
    data = cache[pointer.file]
    if data is _TooDeep:
        return "%s nests too deeply to read" % pointer.file
    if data is _Unreadable:
        return "%s is not valid JSON" % pointer.file
    if not _has_key(data, pointer.key):
        return "key \"%s\" is not in %s" % (pointer.key, pointer.file)
    return ""


class _Unreadable:
    pass


class _TooDeep:
    pass


# ---- The product check ------------------------------------------------------

@dataclass
class ProductState:
    index: dict
    cfg: RepoConfig
    scan: ScanResult
    impl: Dict[str, List[tuple]] = field(default_factory=dict)
    verify: Dict[str, List[tuple]] = field(default_factory=dict)
    pointer_failures: Dict[str, List[str]] = field(default_factory=dict)

    def in_scope(self, sid: str) -> bool:
        return bool(set(self.index["statements"][sid]["applies"]) & set(self.cfg.components))

    def verified(self, sid: str) -> bool:
        return bool(self.verify.get(sid)) and not self.pointer_failures.get(sid)

    def state(self, sid: str) -> str:
        if self.verified(sid):
            return "verified"
        if self.impl.get(sid):
            return "implemented"
        return "missing"


def counts(scan: ScanResult) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for occ in scan.occurrences:
        out[occ.name] = out.get(occ.name, 0) + 1
    return out


def load_product(root: str, untracked: bool = True):
    """Read the pinned spec and the repository's config, scan, and resolve evidence.

    `untracked` false reads only files git tracks, so the ledger records what CI sees.
    """
    _, index = load_index_file(os.path.join(root, INDEX), INDEX)
    cfg, problems = load_repo(root, index)
    scanner = Scanner(name_rules(index), synonyms(index), cfg.exceptions)
    paths = select(list_files(root, untracked), cfg.include, cfg.exclude)
    result = scanner.scan(root, paths)
    state = ProductState(index, cfg, result)
    statements = index["statements"]
    for marker in result.markers:
        ident, plus, ver = marker.inner.partition("+")
        version = int(ver) if plus and ver.isdigit() else 1 if not plus else None
        # Only a marker at the pinned version counts toward implemented or verified.
        if ident in statements and version == statements[ident]["version"]:
            table = state.impl if marker.verb == "impl" else state.verify if marker.verb == "verify" else None
            if table is not None:
                table.setdefault(ident, []).append((marker.path, marker.line))
    cache: dict = {}
    for sid, pointers in cfg.evidence.items():
        for p in pointers:
            why = resolve(root, p, cache)
            if why:
                state.pointer_failures.setdefault(sid, []).append(why)
    return state, problems


def _marker_text(verb: str, sid: str, version: int) -> str:
    return "spec[%s %s%s]" % (verb, sid, "" if version == 1 else "+%d" % version)


def check_product(root: str, diff_base: Optional[str] = None):
    """Return (problems, report, summary)."""
    problems, lock = check_lock(root)
    state, more = load_product(root)
    problems += more
    index = state.index
    statements = index["statements"]
    ledger_text, ledger, more = load_ledger(root, index)
    problems += more
    report: List[dict] = []

    # Gates 2 and 3: markers.
    for m in state.scan.markers:
        ident, plus, ver = m.inner.partition("+")
        version = None
        if ID_RE.match(ident) and (not plus or re.match(r"^[1-9][0-9]*$", ver) and int(ver) >= 2):
            version = int(ver) if plus else 1
        if version is None:
            problems.append(Problem(m.path, m.line, "malformed marker spec[%s %s]" % (m.verb, m.inner),
                                    "write spec[%s id] or spec[%s id+N] with an id from the spec" % (m.verb, m.verb), gate="2"))
            continue
        stmt = statements.get(ident)
        if stmt is None:
            new = renamed_to(index, ident)
            if new:
                problems.append(Problem(
                    m.path, m.line, "marker cites %s, which was renamed to %s" % (ident, new),
                    "write %s" % _marker_text(m.verb, new, statements[new]["version"]), gate="2"))
            else:
                problems.append(Problem(
                    m.path, m.line, "marker cites %s, which is not in the pinned spec" % ident,
                    "find the right id with vapor-spec find, or sync a spec that holds it", gate="2"))
            continue
        if stmt["status"] == "retired":
            target = stmt["replaced-by"]
            problems.append(Problem(
                m.path, m.line, "marker cites retired statement %s" % ident,
                ("cite %s instead, or remove the marker" % _marker_text(m.verb, target, statements[target]["version"])
                 if target in statements else "remove the marker"),
                detail="replaced by %s" % target if target else "", gate="2"))
            continue
        if version > stmt["version"]:
            problems.append(Problem(
                m.path, m.line, "marker cites version %d of %s; the pinned spec holds version %d" % (version, ident, stmt["version"]),
                "write %s, or sync the spec that holds the newer version" % _marker_text(m.verb, ident, stmt["version"]), gate="2"))
        elif version < stmt["version"]:
            problems.append(Problem(
                m.path, m.line, "marker cites version %d of %s; the pinned spec holds version %d" % (version, ident, stmt["version"]),
                "review this code against the new text (vapor-spec show %s), then write %s" % (
                    ident, _marker_text(m.verb, ident, stmt["version"])),
                detail="now: %s" % stmt["text"], gate="3"))
        if m.verb == "impl" and stmt["status"] == "proposed":
            report.append({"kind": "impl-on-proposed", "id": ident, "file": m.path, "line": m.line,
                           "message": "impl marker on proposed statement %s" % ident})

    # Gate 4: retired-name counts.
    current = counts(state.scan)
    retired = retired_names(index)
    added = None
    if diff_base:
        added, err = added_lines(root, diff_base)
        if added is None:
            raise Fatal(Problem("<command line>", 1, "git diff against \"%s\" failed: %s" % (diff_base, err),
                                "pass a commit or branch that exists, such as origin/main", malformed=True))
    for name in sorted(retired):
        term = retired[name]
        have = current.get(name, 0)
        stored = ledger["names"].get(name)
        if stored is None:
            if have:
                problems.append(Problem(
                    LEDGER, 1, "retired name \"%s\" has %s and no ledger entry" % (name, plural(have, "occurrence")),
                    "run vapor-spec ledger --init to record the starting count",
                    detail="glossary: %s (was \"%s\" until %s)" % (term["name"], name, term["since"]), gate="4"))
            continue
        if have > stored:
            line = json_line(ledger_text, name)
            if added is None:
                problems.append(Problem(
                    LEDGER, line, "retired name \"%s\": %s, the ledger allows %d" % (name, plural(have, "occurrence"), stored),
                    "rename the new uses to \"%s\"; run check with --diff-base REF to list the lines your change added" % term["name"],
                    detail="glossary: %s (was \"%s\" until %s)" % (term["name"], name, term["since"]), gate="4"))
            else:
                listed = [o for o in state.scan.occurrences if o.name == name and _is_added(o, added)]
                if not listed:
                    problems.append(Problem(
                        LEDGER, line, "retired name \"%s\": %s, the ledger allows %d, and no added line holds it" % (
                            name, plural(have, "occurrence"), stored),
                        "rename %s of \"%s\" to \"%s\"" % (plural(have - stored, "use"), name, term["name"]),
                        detail="glossary: %s (was \"%s\" until %s)" % (term["name"], name, term["since"]), gate="4"))
                for o in listed:
                    problems.append(name_problem(o, term))
        elif have < stored:
            report.append({"kind": "below-ledger", "name": name, "count": have, "ledger": stored,
                           "message": "\"%s\": %s, below the ledger's %d; run vapor-spec ledger --tighten" % (
                               name, plural(have, "occurrence"), stored)})

    # Gate 5: evidence pointers.
    for sid, pointers in sorted(state.cfg.evidence.items()):
        cache: dict = {}
        for p in pointers:
            why = resolve(root, p, cache)
            if why:
                problems.append(Problem(REPO, p.line, "evidence pointer for %s does not resolve: %s" % (sid, why),
                                        "restore the evidence, or correct the pointer in .spec/repo.json", gate="5"))

    # Gate 6: verified statements stay verified.
    for sid in ledger["verified"]:
        if sid not in statements:
            continue
        if not state.verified(sid):
            reasons = []
            if not state.verify.get(sid):
                reasons.append("no verify marker")
            reasons += state.pointer_failures.get(sid, [])
            problems.append(Problem(
                LEDGER, json_line(ledger_text, sid), "%s reached verified here and is no longer verified: %s" % (sid, "; ".join(reasons)),
                "restore the verify marker and evidence, or remove %s from the verified list in the same change" % sid, gate="6"))

    # Report only.
    for sid in sorted(statements):
        stmt = statements[sid]
        if not state.in_scope(sid):
            continue
        if stmt["status"] == "accepted" and not state.impl.get(sid):
            report.append({"kind": "no-impl", "id": sid, "message": "%s is accepted and in scope with no impl marker" % sid})
        if state.impl.get(sid) and not state.verify.get(sid):
            report.append({"kind": "no-verify", "id": sid, "message": "%s has impl and no verify marker" % sid})
        if state.verified(sid) and sid not in ledger["verified"]:
            report.append({"kind": "newly-verified", "id": sid, "verify": _where(state.verify[sid]),
                           "message": "%s is verified (verify at %s) and not in the ledger; run vapor-spec ledger --tighten to record it"
                           % (sid, ", ".join(_where(state.verify[sid])))})
        if state.verified(sid):
            have_kinds = {p.kind for p in state.cfg.evidence.get(sid, [])}
            missing = [k for k in stmt["evidence"] if k not in ("test", "none") and k not in have_kinds]
            if missing:
                report.append({"kind": "no-pointer", "id": sid, "evidence": missing,
                               "message": "%s counts as verified with no evidence pointer for %s; its proof is the verify marker at %s"
                               % (sid, ", ".join(missing), ", ".join(_where(state.verify[sid])))})
    for (term, phrase), hits in sorted(state.scan.synonyms.items()):
        first = ", ".join("%s:%d" % h for h in hits[:3])
        report.append({"kind": "synonym", "term": term, "synonym": phrase, "count": len(hits),
                       "locations": [{"file": f, "line": n} for f, n in hits],
                       "message": "refused synonym \"%s\" of %s: %d (%s%s)" % (phrase, term, len(hits), first, ", ..." if len(hits) > 3 else "")})
    for reason, paths in sorted(state.scan.skipped.items()):
        one, many = {"large": ("file over 2 MiB", "files over 2 MiB"), "binary": ("binary file", "binary files"),
                     "link": ("symbolic link", "symbolic links")}[reason]
        more = ", and %d more" % (len(paths) - 5) if len(paths) > 5 else ""
        report.append({"kind": "skipped", "reason": reason, "files": paths,
                       "message": "skipped %d %s: %s%s" % (len(paths), one if len(paths) == 1 else many,
                                                          ", ".join(paths[:5]), more)})
    for i, (name, glob) in enumerate(state.cfg.exceptions):
        if i not in state.scan.exceptions_used:
            report.append({"kind": "unused-exception", "name": name, "path": glob.pattern,
                           "file": REPO, "line": state.cfg.exception_lines[i],
                           "message": "exception for \"%s\" at %s matches no use; remove it" % (name, glob.pattern)})

    if diff_base:
        more, review = compare_with_base(root, diff_base, lock, index, ledger, ledger_text, state.cfg)
        problems += more
        report += review

    summary = {
        "pinned": {"commit": lock["commit"], "sha256": lock["sha256"]},
        "files": state.scan.files,
        "names": {name: {"count": current.get(name, 0), "ledger": ledger["names"].get(name),
                         "excepted": state.scan.excepted.get(name, 0)} for name in sorted(retired)},
    }
    return problems, report, summary


def _where(places) -> List[str]:
    return ["%s:%d" % p for p in places]


def _is_added(o, added) -> bool:
    if o.path.endswith("/"):
        # A directory is new when a file under it is new.
        return any(p.startswith(o.path) and 0 in lines for p, lines in added.items())
    return o.line in added.get(o.path, ())


# ---- History: what changed since --diff-base --------------------------------

def git_show(root: str, ref: str, rel: str) -> Optional[bytes]:
    """The bytes of rel (relative to root) at ref, or None when ref does not hold the file."""
    proc = subprocess.run(["git", "-C", root, "show", "%s:./%s" % (ref, rel)],
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    return proc.stdout if proc.returncode == 0 else None


def _json_at(root: str, ref: str, rel: str):
    raw = git_show(root, ref, rel)
    if raw is None:
        return None
    try:
        return json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return None


def _ref_exists(root: str, ref: str) -> bool:
    try:
        done = subprocess.run(["git", "-C", root, "rev-parse", "--verify", "--quiet", ref + "^{commit}"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return done.returncode == 0


def compare_with_base(root: str, ref: str, lock: dict, index: dict, ledger: dict, ledger_text: str, cfg: RepoConfig):
    """Compare .spec/ with its state at ref. Returns (problems, report)."""
    problems: List[Problem] = []
    report: List[dict] = []

    def review(what, message, **extra):
        item = {"kind": "review", "what": what, "message": message}
        item.update(extra)
        report.append(item)

    old_lock = _json_at(root, ref, LOCK)
    old_index = _json_at(root, ref, INDEX)
    try:
        old_index = validate_index(old_index, INDEX) if old_index is not None else None
    except Fatal:
        old_index = None
    if isinstance(old_lock, dict) and isinstance(old_lock.get("sha256"), str) and old_lock["sha256"] != lock["sha256"]:
        if old_lock.get("commit") == lock["commit"]:
            problems.append(Problem(
                LOCK, 1, ".spec/index.json changed since %s under the same spec commit %s" % (ref, lock["commit"][:12]),
                "restore .spec/index.json and .spec/lock.json from %s, or sync the index built at a new spec commit" % ref,
                detail="sha256 %s at %s, %s now" % (old_lock["sha256"][:12], ref, lock["sha256"][:12]), gate="1"))
        report += [{"kind": "pinned-spec", "message": m} for m in spec_changes(old_lock, lock, old_index, index)]

    # Ledger counts may only fall.
    old_ledger = _json_at(root, ref, LEDGER)
    if isinstance(old_ledger, dict) and isinstance(old_ledger.get("names"), dict):
        old_names = old_ledger["names"]
        old_retired = retired_names(old_index) if old_index is not None else retired_names(index)
        for name, count in sorted(ledger["names"].items()):
            before = old_names.get(name)
            if not isinstance(before, int) or isinstance(before, bool):
                if name not in old_retired:
                    continue  # a rename that arrived with this sync
                before = 0  # check at ref passed with no entry, so the count was 0
            if count > before:
                problems.append(Problem(
                    LEDGER, json_line(ledger_text, name),
                    "ledger count for \"%s\" rose from %d to %d since %s" % (name, before, count, ref),
                    "set it back to %d and rename the new uses; ledger counts only fall" % before, gate="4"))
        old_verified = old_ledger.get("verified")
        if isinstance(old_verified, list):
            for sid in sorted(set(v for v in old_verified if isinstance(v, str)) - set(ledger["verified"])):
                review("verified", "%s left the verified list since %s" % (sid, ref), id=sid)

    # Scope and exceptions decide what is counted.
    old_repo = _json_at(root, ref, REPO)
    if old_repo is None and old_lock is None and _ref_exists(root, ref):
        # The first pin: everything that lowers the count is new, so list all of it.
        review("pin", "%s has no spec pin; this change adds the first one, at spec %s" % (ref, lock["commit"][:12]))
        old_repo = {}
    if isinstance(old_repo, dict):
        old_scan = old_repo.get("scan") if isinstance(old_repo.get("scan"), dict) else {}
        old_exclude = set(x for x in old_scan.get("exclude", []) if isinstance(x, str))
        for pattern in sorted(set(cfg.exclude) - old_exclude):
            review("scope", "scan.exclude added %s since %s" % (pattern, ref), path=pattern)
        old_include = old_scan.get("include")
        if cfg.include is not None:
            if not isinstance(old_include, list):
                review("scope", "scan.include now limits the scan to %s since %s" % (", ".join(cfg.include), ref))
            else:
                for pattern in sorted(set(x for x in old_include if isinstance(x, str)) - set(cfg.include)):
                    review("scope", "scan.include dropped %s since %s" % (pattern, ref), path=pattern)
        old_exceptions = set()
        for e in old_repo.get("exceptions", []) if isinstance(old_repo.get("exceptions"), list) else []:
            if isinstance(e, dict):
                old_exceptions.add((e.get("name"), e.get("path")))
        for name, glob in cfg.exceptions:
            if (name, glob.pattern) not in old_exceptions:
                review("exception", "exception added for %s at %s since %s" % (name, glob.pattern, ref),
                       name=name, path=glob.pattern)
        old_components = old_repo.get("components")
        if isinstance(old_components, list):
            for c in sorted(set(x for x in old_components if isinstance(x, str)) - set(cfg.components)):
                review("scope", "component %s left .spec/repo.json since %s" % (c, ref))
    return problems, report


def spec_changes(old_lock: dict, lock: dict, old: Optional[dict], new: dict) -> List[str]:
    """Lines that say what a new pin changed: commit, terms, retired names, statements."""
    lines = ["pinned spec moved from %s to %s" % (str(old_lock.get("commit", ""))[:12], lock["commit"][:12])]
    if old is None:
        return lines
    for name in sorted(set(old["terms"]) | set(new["terms"])):
        a, b = old["terms"].get(name), new["terms"].get(name)
        if a is None:
            lines.append("added term %s" % name)
        elif b is None:
            lines.append("removed term %s" % name)
        else:
            if a["status"] != b["status"]:
                lines.append("term %s went from %s to %s" % (name, a["status"], b["status"]))
            for gone in sorted(set(a["was"]) - set(b["was"])):
                lines.append("term %s no longer retires \"%s\"" % (name, gone))
            for added in sorted(set(b["was"]) - set(a["was"])):
                lines.append("term %s now retires \"%s\"" % (name, added))
            if a["ignore"] != b["ignore"]:
                lines.append("term %s changed its ignore patterns" % name)
    for sid in sorted(set(old["statements"]) | set(new["statements"])):
        a, b = old["statements"].get(sid), new["statements"].get(sid)
        if a is None:
            lines.append("added statement %s" % sid)
        elif b is None:
            lines.append("removed statement %s" % sid)
        else:
            if a["version"] != b["version"]:
                lines.append("statement %s went from version %d to %d" % (sid, a["version"], b["version"]))
            elif a["hash"] != b["hash"]:
                lines.append("statement %s changed its wording at version %d" % (sid, b["version"]))
            for key in ("status", "applies", "evidence"):
                if a[key] != b[key]:
                    lines.append("statement %s changed %s" % (sid, key))
    return lines


def name_problem(o, term) -> Problem:
    new = suggest(o.identifier, o.name, term["name"])
    rename = "rename to %s" % new if new else "use \"%s\"" % term["name"]
    kept = ""
    if term["kept"]:
        kept = ", or if this is a sense the glossary keeps for \"%s\", add an exception with a reason to .spec/repo.json" % o.name
    return Problem(
        o.path, o.line, "retired name \"%s\" in %s" % (o.name, o.identifier),
        rename + kept,
        detail="glossary: %s (was \"%s\" until %s)" % (term["name"], o.name, term["since"]), gate="4")


def ledger_command(root: str, init: bool):
    """Write or tighten the ledger. Returns a list of lines describing the change.

    Counts come from the files git tracks, which are the files CI reads.
    """
    require_lock(root)
    state, problems = load_product(root, untracked=False)
    blocking = [p for p in problems if p.gate == "7"]
    if blocking:
        raise Fatal([Problem(p.file, p.line, p.message, p.fix, p.detail, p.gate, malformed=True) for p in blocking])
    current = counts(state.scan)
    retired = retired_names(state.index)
    exists = os.path.isfile(os.path.join(root, LEDGER))
    changes = []
    if exists:
        _, ledger, more = load_ledger(root, state.index)
    else:
        if not init:
            raise Fatal(Problem(LEDGER, 1, ".spec/ledger.json is missing", "run vapor-spec ledger --init", malformed=True))
        ledger = {"names": {}, "verified": []}
    for name in sorted(retired):
        have = current.get(name, 0)
        if name not in ledger["names"]:
            if init:
                ledger["names"][name] = have
                changes.append("%s: recorded %d" % (name, have))
        elif not init and have < ledger["names"][name]:
            changes.append("%s: %d -> %d" % (name, ledger["names"][name], have))
            ledger["names"][name] = have
    for sid in sorted(state.index["statements"]):
        if state.in_scope(sid) and state.verified(sid) and sid not in ledger["verified"]:
            ledger["verified"].append(sid)
            changes.append("verified: added %s" % sid)
    write_ledger(root, ledger)
    return changes
