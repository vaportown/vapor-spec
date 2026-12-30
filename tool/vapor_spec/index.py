# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Build index.json from the spec repository and enforce its rules."""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

from . import INDEX_FORMAT
from .parse import (
    DECISION_PATH_RE,
    EVIDENCE_KINDS,
    Statement,
    Term,
    parse_components,
    parse_decision,
    parse_statements,
    parse_terms,
)
from .problems import Fatal, Problem
from .words import blank_quotes, matches, words

# Language names a statement id may not use as a segment (FORMAT.md, Ids).
LANGUAGES = frozenset((
    "bash", "c", "clojure", "cpp", "csharp", "css", "dart", "elixir", "erlang", "fish", "fsharp",
    "go", "haskell", "html", "java", "javascript", "js", "jsx", "kotlin", "lean", "lua", "objc",
    "objective-c", "objectivec", "ocaml", "perl", "php", "powershell", "python", "ruby", "rust",
    "scala", "shell", "sql", "swift", "tla", "ts", "tsx", "typescript", "zig", "zsh",
))

# Fields whose text the retired-name rule does not read.
EXEMPT_FIELDS = frozenset(("was", "kept", "note", "ignore"))


@dataclass
class Spec:
    root: str
    terms: List[Term] = field(default_factory=list)
    statements: List[Statement] = field(default_factory=list)
    components: Dict[str, dict] = field(default_factory=dict)
    areas: List[str] = field(default_factory=list)
    decisions: Dict[str, object] = field(default_factory=dict)
    problems: List[Problem] = field(default_factory=list)


def is_spec_repository(root: str) -> bool:
    return (os.path.isfile(os.path.join(root, "glossary.md"))
            and os.path.isfile(os.path.join(root, "components.json")))


def _read(root: str, rel: str) -> str:
    """Read a source file as UTF-8. A leading byte order mark is dropped.

    A file that cannot be read or decoded stops the command with its path and line.
    """
    try:
        with open(os.path.join(root, rel), "rb") as f:
            data = f.read()
    except OSError as err:
        raise Fatal(Problem(rel, 1, "cannot read %s: %s" % (rel, err.strerror or err),
                            "make %s a readable file" % rel, malformed=True))
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as err:
        line = data[:err.start].count(b"\n") + 1
        raise Fatal(Problem(rel, line, "byte 0x%02x is not UTF-8" % data[err.start],
                            "save %s as UTF-8" % rel, malformed=True))


def text_hash(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_spec(root: str) -> Spec:
    """Parse every source file and apply every rule that needs no earlier index."""
    spec = Spec(root)
    problems = spec.problems
    components_text = _read(root, "components.json")
    spec.components, spec.areas, more = parse_components("components.json", components_text)
    problems += more
    terms, more = parse_terms("glossary.md", _read(root, "glossary.md"))
    spec.terms = terms
    problems += more
    behaviour = os.path.join(root, "behaviour")
    if os.path.isdir(behaviour):
        for name in sorted(os.listdir(behaviour)):
            if not name.endswith(".md"):
                continue
            rel = "behaviour/" + name
            statements, more = parse_statements(rel, _read(root, rel))
            spec.statements += statements
            problems += more
    decisions_dir = os.path.join(root, "decisions")
    if os.path.isdir(decisions_dir):
        for name in sorted(os.listdir(decisions_dir)):
            if not name.endswith(".md"):
                continue
            rel = "decisions/" + name
            decision, more = parse_decision(rel, name, _read(root, rel))
            problems += more
            if decision is None:
                continue
            if decision.number in spec.decisions:
                problems.append(Problem(
                    rel, 1, "decision number %s is also used by %s" % (decision.number, spec.decisions[decision.number].file),
                    "give this decision the next unused number"))
            else:
                spec.decisions[decision.number] = decision
    _rules(spec)
    return spec


def _rules(spec: Spec) -> None:
    problems = spec.problems
    decision_files = {d.file for d in spec.decisions.values()}

    for d in spec.decisions.values():
        if d.superseded_by and d.superseded_by not in spec.decisions:
            problems.append(Problem(
                d.file, d.status_line, "superseded by %s, which does not exist" % d.superseded_by,
                "name an existing decision number"))

    def check_source(owner, value, line):
        if DECISION_PATH_RE.match(value) and value not in decision_files:
            problems.append(Problem(
                owner.file, line, "source %s does not exist" % value,
                "add the decision record %s, or point the source at an existing one" % value))

    # Terms: unique names, unique retired names. Two names that give the same
    # id segment, such as "needs you" and "needs-you", are the same name.
    by_name = {}
    retired = {}
    for term in spec.terms:
        key = term_key(term.name)
        if key in by_name:
            first = by_name[key]
            problems.append(Problem(
                term.file, term.line, "term \"%s\" is defined twice" % term.name,
                "merge it with the entry at %s:%d" % (first.file, first.line)))
        else:
            by_name[key] = term
        if term.source[0]:
            check_source(term, *term.source)
    for term in spec.terms:
        for name, line in term.was:
            if name in retired and retired[name] is not term:
                problems.append(Problem(
                    term.file, line, "retired name \"%s\" is also retired by term[%s]" % (name, retired[name].name),
                    "record each retired name under one term"))
            retired.setdefault(name, term)
            if term_key(name) in by_name:
                problems.append(Problem(
                    term.file, line, "retired name \"%s\" is the name of term[%s]" % (name, by_name[term_key(name)].name),
                    "a current term cannot also be a retired name; remove one of them"))

    term_segments = {term_key(t.name) for t in spec.terms}
    repositories = set()
    for value in spec.components.values():
        for repo in value["repositories"]:
            repositories.add(repo.split("/", 1)[1].lower())

    # Statements: unique ids, segments, components, targets.
    by_id = {}
    for stmt in spec.statements:
        if stmt.id in by_id:
            first = by_id[stmt.id]
            problems.append(Problem(
                stmt.file, stmt.line, "statement id %s is used twice" % stmt.id,
                "ids are never reused; give this statement a new id (first use at %s:%d)" % (first.file, first.line)))
        else:
            by_id[stmt.id] = stmt
    former = {}
    for stmt in spec.statements:
        for old, line in stmt.was:
            if old in by_id:
                problems.append(Problem(
                    stmt.file, line, "former id %s of %s is the id of a current statement" % (old, stmt.id),
                    "ids are never reused; remove the 'was' field or rename the other statement"))
            if old in former and former[old] is not stmt:
                problems.append(Problem(
                    stmt.file, line, "former id %s is also claimed by %s" % (old, former[old].id),
                    "record a former id under one statement"))
            former.setdefault(old, stmt)
    for stmt in spec.statements:
        segments = stmt.id.split(".")
        if segments[0] not in term_segments and segments[0] not in spec.areas:
            problems.append(Problem(
                stmt.file, stmt.line, "first segment \"%s\" of %s is neither a glossary term nor an area" % (segments[0], stmt.id),
                "start the id with a term (lowercase, spaces as hyphens) or add the area to components.json"))
        for segment in segments:
            if segment in repositories:
                problems.append(Problem(
                    stmt.file, stmt.line, "segment \"%s\" of %s names a repository" % (segment, stmt.id),
                    "name the behaviour, not where it lives"))
            elif segment in LANGUAGES:
                problems.append(Problem(
                    stmt.file, stmt.line, "segment \"%s\" of %s names a language" % (segment, stmt.id),
                    "name the behaviour, not the language that implements it"))
        for component in stmt.applies:
            if component not in spec.components:
                problems.append(Problem(
                    stmt.file, stmt.applies_line, "unknown component \"%s\" in %s" % (component, stmt.id),
                    "use components from components.json: %s" % ", ".join(sorted(spec.components))))
        if stmt.source[0]:
            check_source(stmt, *stmt.source)
        if stmt.replaced_by is not None:
            target, line = stmt.replaced_by
            if stmt.status != "retired":
                problems.append(Problem(
                    stmt.file, line, "%s has replaced-by but its status is %s" % (stmt.id, stmt.status),
                    "set '- status: retired' or remove replaced-by"))
            if target == stmt.id:
                problems.append(Problem(
                    stmt.file, line, "%s is replaced by itself" % stmt.id, "name the statement that took over"))
            elif target not in by_id:
                hint = ""
                if target in former:
                    hint = " (it was renamed to %s)" % former[target].id
                problems.append(Problem(
                    stmt.file, line, "replaced-by %s does not exist%s" % (target, hint),
                    "name the current id of the statement that took over"))

    # Retired names of ruled terms may not appear in any entry's text.
    # A use inside a match of the owning term's `ignore` patterns is a sense the
    # glossary keeps, such as "vapor.town account", and is not counted.
    ruled = [(name, term) for term in spec.terms if term.status == "ruled" for name, _ in term.was]
    kept = {}
    for _, term in ruled:
        if term.name not in kept:
            patterns = []
            for value, _ in term.ignore:
                try:
                    patterns.append(re.compile(value))
                except re.error:
                    pass  # parse already reported it
            kept[term.name] = patterns
    if ruled:
        for entry in list(spec.terms) + list(spec.statements):
            own = entry.name if isinstance(entry, Term) else entry.id
            for word, a, b in words(own):
                for name, owner in ruled:
                    if matches(word, name) and not _inside_match(kept[owner.name], own, a, b):
                        kind = "term name" if isinstance(entry, Term) else "id"
                        problems.append(Problem(
                            entry.file, entry.line, "%s %s holds the retired name \"%s\"" % (kind, own, name),
                            "use \"%s\" in the %s%s" % (owner.name, kind, "" if isinstance(entry, Term) else
                                                         ", and keep the old id under '- was:' if it was built before"),
                            detail="glossary: %s (was \"%s\" until %s)" % (owner.name, name, owner.since)))
            label = "term[%s]" % entry.name if isinstance(entry, Term) else "spec[%s]" % entry.id
            lines = list(entry.body) + [(n, v) for k, v, n in entry.fields if k not in EXEMPT_FIELDS]
            for number, text in lines:
                for word, a, b in words(blank_quotes(text)):
                    for name, owner in ruled:
                        if matches(word, name) and not _inside_match(kept[owner.name], text, a, b):
                            problems.append(Problem(
                                entry.file, number,
                                "retired name \"%s\" in %s: \"%s\"" % (name, label, _context(text, a, b)),
                                "write \"%s\", or put the word in quotation marks when the text quotes the old name" % owner.name,
                                detail="glossary: %s (was \"%s\" until %s)" % (owner.name, name, owner.since)))


def _inside_match(patterns, text: str, a: int, b: int) -> bool:
    """True when a match of one of the patterns covers text[a:b]."""
    for p in patterns:
        for x in p.finditer(text):
            if x.start() <= a and b <= x.end() and x.end() > x.start():
                return True
    return False


def term_key(name: str) -> str:
    """The form two term names are compared in: lowercase, spaces as hyphens."""
    return name.lower().replace(" ", "-")


def _context(text: str, start: int, end: int, around: int = 2) -> str:
    """The space-separated chunk holding text[start:end], with up to `around` chunks on each side.

    The chunks are cut from the original text, so punctuation glued to the
    word, such as backticks or a plural ending, stays where it was.
    """
    chunks = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
    k = 0
    for i, (a, b) in enumerate(chunks):
        if a <= start < b:
            k = i
            break
    s = chunks[max(0, k - around)][0]
    e = chunks[min(len(chunks) - 1, k + around)][1]
    return " ".join(text[s:e].split())


def _term_json(term: Term) -> dict:
    return {
        "file": term.file,
        "ignore": [p for p, _ in term.ignore],
        "kept": term.kept,
        "line": term.line,
        "never": list(term.never),
        "note": list(term.note),
        "since": term.since,
        "source": term.source[0],
        "status": term.status,
        "text": term.text,
        "was": [n for n, _ in term.was],
    }


def _statement_json(stmt: Statement, editorial: List[str]) -> dict:
    return {
        "applies": list(stmt.applies),
        "critical": stmt.critical,
        "editorial": list(editorial),
        "evidence": list(stmt.evidence),
        "file": stmt.file,
        "hash": text_hash(stmt.text),
        "line": stmt.line,
        "note": list(stmt.note),
        "replaced-by": stmt.replaced_by[0] if stmt.replaced_by else None,
        "source": stmt.source[0],
        "status": stmt.status,
        "text": stmt.text,
        "version": stmt.version,
        "was": [old for old, _ in stmt.was],
    }


def previous_ids(base: dict, sid: str, former: Iterable[str]) -> List[str]:
    """A rename carries one version history, regardless of the order of was lines."""
    return sorted(({sid} | set(former)) & base.keys())


def build_index(spec: Spec, baseline: Optional[dict] = None, editorial: bool = False,
                recorded: Optional[dict] = None):
    """Return (index, problems). Compares statement text with the baseline index.

    A text change at the same version passes when `editorial` is set, or when
    the `recorded` index already lists the baseline hash as a wording-only edit
    and holds the new text.
    """
    problems = []
    statements = {}
    has_baseline = isinstance(baseline, dict)
    base = baseline.get("statements", {}) if has_baseline else {}
    rec = (recorded or {}).get("statements", {}) if isinstance(recorded, dict) else {}
    current_ids = {s.id for s in spec.statements}
    renamed = {old: s.id for s in spec.statements for old, _ in s.was}
    for stmt in spec.statements:
        h = text_hash(stmt.text)
        history = []
        label = stmt.id
        predecessors = previous_ids(base, stmt.id, (name for name, _ in stmt.was))
        old = None
        if len(predecessors) > 1:
            problems.append(Problem(
                stmt.file, stmt.line, "statement %s combines previous ids %s" % (stmt.id, ", ".join(predecessors)),
                "keep one predecessor and mark the others retired with '- replaced-by: %s'" % stmt.id))
        elif predecessors:
            previous = predecessors[0]
            old = base[previous]
            if previous != stmt.id:
                label = "%s (was %s)" % (stmt.id, previous)
        elif has_baseline and stmt.version > 1:
            problems.append(Problem(
                stmt.file, stmt.line, "new statement %s starts at version %d" % (stmt.id, stmt.version),
                "write spec[%s] with no suffix; a version counts changes of meaning after the statement "
                "was first built. If index.json was deleted, restore it from git and build again" % stmt.id))
        if isinstance(old, dict):
            old_version = old.get("version", 1)
            old_hash = old.get("hash")
            if stmt.version < old_version:
                problems.append(Problem(
                    stmt.file, stmt.line, "%s went from version %d back to %d" % (label, old_version, stmt.version),
                    "versions only rise; write spec[%s+%d] or higher" % (stmt.id, old_version)))
            elif stmt.version == old_version:
                history = list(old.get("editorial", []))
                if old_hash != h:
                    r = rec.get(stmt.id)
                    already = (isinstance(r, dict) and r.get("version") == stmt.version and r.get("hash") == h
                               and old_hash in r.get("editorial", []))
                    if editorial or already:
                        if old_hash not in history:
                            history.append(old_hash)
                    else:
                        problems.append(Problem(
                            stmt.file, stmt.line, "text of %s changed at version %d" % (label, stmt.version),
                            "for a change of meaning write spec[%s+%d]; for a wording-only change run "
                            "vapor-spec build --editorial" % (stmt.id, stmt.version + 1)))
        statements[stmt.id] = _statement_json(stmt, history)
    for old_id in sorted(base):
        if old_id not in current_ids and old_id not in renamed:
            problems.append(Problem(
                "index.json", 1, "statement %s was removed" % old_id,
                "ids are never reused or removed; restore it with '- status: retired', "
                "or record the rename with '- was: %s' on its new entry" % old_id))
    by_id = {s.id: s for s in spec.statements}
    for old_id in sorted(base):
        entry = base[old_id]
        holder = by_id.get(old_id) or by_id.get(renamed.get(old_id, ""))
        for former in (entry.get("was", []) if isinstance(entry, dict) else []):
            if holder and renamed.get(former) == holder.id:
                continue
            where = (holder.file, holder.line) if holder else ("index.json", 1)
            problems.append(Problem(
                where[0], where[1], "former id %s must follow the statement recorded under %s" % (former, old_id),
                "keep '- was: %s' on spec[%s] so older markers point to the same statement"
                % (former, holder.id if holder else old_id)))
    index = {
        "areas": sorted(spec.areas),
        "components": {k: {"is": v["is"], "repositories": list(v["repositories"])}
                       for k, v in sorted(spec.components.items())},
        "format": INDEX_FORMAT,
        "statements": statements,
        "terms": {t.name: _term_json(t) for t in spec.terms},
    }
    return index, problems


def render(index: dict) -> str:
    return json.dumps(index, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


# ---- Reading a built index -------------------------------------------------

TERM_FIELDS = {
    "file": str, "ignore": list, "kept": (str, type(None)), "line": int, "never": list, "note": list,
    "since": str, "source": str, "status": str, "text": str, "was": list,
}
STATEMENT_FIELDS = {
    "applies": list, "critical": bool, "editorial": list, "evidence": list, "file": str, "hash": str,
    "line": int, "note": list, "replaced-by": (str, type(None)), "source": str, "status": str,
    "text": str, "version": int, "was": list,
}


def validate_index(data, path: str) -> dict:
    """Check that a loaded index has the shape this tool writes. Raises Fatal."""

    def bad(message):
        return Fatal(Problem(path, 1, message,
                             "rebuild it with vapor-spec build, or sync a built index.json", malformed=True))

    if not isinstance(data, dict):
        raise bad("index is not a JSON object")
    if data.get("format") != INDEX_FORMAT:
        raise Fatal(Problem(
            path, 1, "index format %s is not format %d, which this tool reads" % (data.get("format"), INDEX_FORMAT),
            "use the vapor-spec tool from the same spec commit", malformed=True))
    expected = {"areas", "components", "format", "statements", "terms"}
    if set(data) != expected:
        raise bad("index keys are %s, expected %s" % (", ".join(sorted(data)), ", ".join(sorted(expected))))
    for key, shape in (("terms", TERM_FIELDS), ("statements", STATEMENT_FIELDS)):
        table = data[key]
        if not isinstance(table, dict):
            raise bad("\"%s\" is not an object" % key)
        for name, entry in table.items():
            if not isinstance(entry, dict) or set(entry) != set(shape):
                raise bad("%s entry \"%s\" does not have the fields %s" % (key, name, ", ".join(sorted(shape))))
            for k, t in shape.items():
                value = entry[k]
                wrong = not isinstance(value, t) or (t is int and isinstance(value, bool))
                if not wrong and isinstance(value, list):
                    wrong = not all(isinstance(item, str) for item in value)
                if wrong:
                    raise bad("%s entry \"%s\" has a wrong type for \"%s\"" % (key, name, k))
    components = data["components"]
    if (not isinstance(components, dict) or not isinstance(data["areas"], list)
            or not all(isinstance(a, str) for a in data["areas"])):
        raise bad("'components' or 'areas' has the wrong type")
    for name, value in components.items():
        if (not isinstance(value, dict) or set(value) != {"is", "repositories"} or not isinstance(value["is"], str)
                or not isinstance(value["repositories"], list)
                or not all(isinstance(r, str) for r in value["repositories"])):
            raise bad("component \"%s\" has a wrong type" % name)
    return data


def load_index_file(path: str, label: str):
    """Read and validate an index file. Returns (bytes, data)."""
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        raise Fatal(Problem(label, 1, "%s is missing" % label,
                            "check the path, or run vapor-spec sync INDEX_JSON --commit SHA", malformed=True))
    except OSError as err:
        raise Fatal(Problem(label, 1, "cannot read %s: %s" % (label, err.strerror or err),
                            "check the path", malformed=True))
    try:
        data = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as err:
        raise Fatal(Problem(label, getattr(err, "lineno", 1), "not valid JSON: %s" % err,
                            "rebuild it with vapor-spec build", malformed=True))
    except RecursionError:
        raise Fatal(Problem(label, 1, "nests too deeply to read", "rebuild it with vapor-spec build", malformed=True))
    return raw, validate_index(data, label)


def evidence_kinds():
    return EVIDENCE_KINDS
