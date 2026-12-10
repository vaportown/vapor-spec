# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Read glossary.md, behaviour/*.md, decisions/*.md, and components.json.

Everything here follows FORMAT.md. A line the format does not allow is a
Problem with a file and line. Nothing is skipped quietly.
"""

from __future__ import annotations

import datetime
import json
import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from .problems import Problem

EVIDENCE_KINDS = ("test", "model", "proof", "journey", "budget")
TERM_STATUSES = ("ruled", "proposed")
STATEMENT_STATUSES = ("accepted", "proposed", "retired")

SEGMENT = r"[a-z0-9]+(?:-[a-z0-9]+)*"
SEGMENT_RE = re.compile(r"^%s$" % SEGMENT)
ID_RE = re.compile(r"^%s(?:\.%s){1,3}$" % (SEGMENT, SEGMENT))
TERM_NAME_RE = re.compile(r"^[A-Za-z0-9]+(?:[ .-][A-Za-z0-9]+)*$")
RETIRED_NAME_RE = re.compile(r"^[a-z]+$")
HEADING_RE = re.compile(r"^#{1,6}(?:[ \t]|$)")
MARKER_LINE_RE = re.compile(r"^(term|spec)\[([^\[\]]*)\]$")
# Anything that looks like a marker: indented, spaced, or in another case.
MARKER_LIKE_RE = re.compile(r"^\s*(term|spec)\s*\[", re.IGNORECASE)
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FIELD_RE = re.compile(r"^- ([a-z][a-z-]*): (\S(?:.*\S)?)$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
OWNER_SOURCE_RE = re.compile(r"^owner (\S+)$")
DECISION_PATH_RE = re.compile(r"^decisions/(\d{4})-%s\.md$" % SEGMENT)
DECISION_FILE_RE = re.compile(r"^(\d{4})-%s\.md$" % SEGMENT)
COMPONENT_RE = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")

# (minimum, maximum) occurrences of each key. None means no maximum.
TERM_KEYS = {
    "status": (1, 1),
    "since": (1, 1),
    "source": (1, 1),
    "was": (0, None),
    "kept": (0, 1),
    "never": (0, 1),
    "ignore": (0, None),
    "note": (0, None),
}
STATEMENT_KEYS = {
    "status": (1, 1),
    "source": (1, 1),
    "applies": (1, 1),
    "evidence": (1, 1),
    "critical": (0, 1),
    "was": (0, None),
    "replaced-by": (0, 1),
    "note": (0, None),
}

FORMAT_FIX = "see FORMAT.md for the entry syntax"


@dataclass
class RawEntry:
    kind: str  # "term" or "spec"
    inner: str  # the text inside the brackets
    file: str
    line: int
    body: List[Tuple[int, str]] = field(default_factory=list)
    fields: List[Tuple[str, str, int]] = field(default_factory=list)


@dataclass
class Term:
    name: str
    file: str
    line: int
    status: str = ""
    since: str = ""
    source: Tuple[str, int] = ("", 0)
    was: List[Tuple[str, int]] = field(default_factory=list)
    kept: Optional[str] = None
    never: List[str] = field(default_factory=list)
    ignore: List[Tuple[str, int]] = field(default_factory=list)
    note: List[str] = field(default_factory=list)
    body: List[Tuple[int, str]] = field(default_factory=list)
    fields: List[Tuple[str, str, int]] = field(default_factory=list)

    @property
    def text(self) -> str:
        return normalize(" ".join(t for _, t in self.body))


@dataclass
class Statement:
    id: str
    version: int
    file: str
    line: int
    status: str = ""
    source: Tuple[str, int] = ("", 0)
    applies: List[str] = field(default_factory=list)
    applies_line: int = 0
    evidence: List[str] = field(default_factory=list)
    critical: bool = False
    was: List[Tuple[str, int]] = field(default_factory=list)
    replaced_by: Optional[Tuple[str, int]] = None
    note: List[str] = field(default_factory=list)
    body: List[Tuple[int, str]] = field(default_factory=list)
    fields: List[Tuple[str, str, int]] = field(default_factory=list)

    @property
    def text(self) -> str:
        return normalize(" ".join(t for _, t in self.body))


def normalize(text: str) -> str:
    import unicodedata

    return " ".join(unicodedata.normalize("NFC", text).split())


def valid_date(value: str) -> bool:
    if not DATE_RE.match(value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def parse_marker_id(inner: str):
    """Split `id` or `id+N` into (id, version). Returns (None, reason) when invalid."""
    ident, plus, version = inner.partition("+")
    if not ID_RE.match(ident):
        return None, (
            "id \"%s\" must be two to four dot-separated segments of lowercase letters, "
            "digits, and single hyphens" % ident
        )
    if not plus:
        return (ident, 1), ""
    if not re.match(r"^[1-9][0-9]*$", version) or int(version) < 2:
        return None, "version \"%s\" must be a whole number of 2 or more; no suffix means version 1" % version
    return (ident, int(version)), ""


def split_entries(path: str, text: str, kind: str):
    """Cut a Markdown file into raw entries. kind is the only marker the file may hold.

    Outside an entry, a fenced code block is commentary, so examples of the
    syntax can sit in a fence. A line that looks like a marker but is not one
    at column 0, and a field bullet outside an entry, are errors.
    """
    problems = []
    entries = []
    current = None
    in_fields = False
    fence = ""
    schema = TERM_KEYS if kind == "term" else STATEMENT_KEYS
    if text.startswith("\ufeff"):
        text = text[1:]
    for number, line in enumerate(text.split("\n"), 1):
        line = line[:-1] if line.endswith("\r") else line
        if fence:
            stripped = line.strip()
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                fence = ""
            continue
        f = FENCE_RE.match(line)
        if f and current is None:
            fence = f.group(1)
            continue
        if HEADING_RE.match(line):
            current = None
            continue
        if MARKER_LIKE_RE.match(line) and not (line.startswith("term[") or line.startswith("spec[")):
            problems.append(Problem(
                path, number, "marker \"%s\" does not start at column 0 as term[ or spec[" % line.strip(),
                "write the marker in lowercase at the start of the line, with no space before the bracket",
                malformed=True))
            current = None
            continue
        if line.startswith("term[") or line.startswith("spec["):
            m = MARKER_LINE_RE.match(line)
            if not m:
                problems.append(Problem(
                    path, number, "marker must stand alone on its line",
                    "put the marker on a line of its own, with the entry text on the next line",
                    malformed=True))
                current = None
                continue
            if m.group(1) != kind:
                problems.append(Problem(
                    path, number, "%s[...] entry in a file that holds %s[...] entries" % (m.group(1), kind),
                    "move terms to glossary.md and statements to behaviour/*.md", malformed=True))
                current = None
                continue
            current = RawEntry(kind, m.group(2), path, number)
            entries.append(current)
            in_fields = False
            continue
        if current is None:
            m = FIELD_RE.match(line)
            if m and m.group(1) in schema:
                problems.append(Problem(
                    path, number, "field \"%s\" outside an entry" % m.group(1),
                    "put the field under its entry's marker, with no heading between them", malformed=True))
            continue
        if line.startswith("- ") or line == "-":
            in_fields = True
            m = FIELD_RE.match(line)
            if not m:
                problems.append(Problem(
                    path, number, "malformed field \"%s\"" % line,
                    "write each field as '- key: value' on one line", malformed=True))
                continue
            current.fields.append((m.group(1), m.group(2), number))
            continue
        if in_fields:
            if line.strip():
                problems.append(Problem(
                    path, number, "text after the fields of %s[%s]" % (current.kind, current.inner),
                    "end the entry with its fields; put commentary under a heading or before the next marker's heading",
                    malformed=True))
            continue
        current.body.append((number, line))
    for entry in entries:
        while entry.body and not entry.body[0][1].strip():
            entry.body.pop(0)
        while entry.body and not entry.body[-1][1].strip():
            entry.body.pop()
    return entries, problems


def _collect(raw: RawEntry, schema: dict, label: str):
    problems = []
    values = {}
    for key, value, number in raw.fields:
        if key not in schema:
            problems.append(Problem(
                raw.file, number, "unknown key \"%s\" in %s" % (key, label),
                "use one of: %s" % ", ".join(schema), malformed=True))
            continue
        values.setdefault(key, []).append((value, number))
    for key, (low, high) in schema.items():
        got = values.get(key, [])
        if len(got) < low:
            problems.append(Problem(
                raw.file, raw.line, "%s has no \"%s\" field" % (label, key),
                "add '- %s: ...' after the entry text" % key, malformed=True))
        if high is not None and len(got) > high:
            problems.append(Problem(
                raw.file, got[high][1], "%s has more than %d \"%s\" field%s" % (label, high, key, "" if high == 1 else "s"),
                "keep one '- %s:' field" % key, malformed=True))
    if not raw.body:
        problems.append(Problem(
            raw.file, raw.line, "%s has no text" % label,
            "write the definition or statement on the lines after the marker", malformed=True))
    return values, problems


def _comma_list(value: str, number: int, path: str, label: str, key: str, problems):
    items = [item.strip() for item in value.split(",")]
    if any(not item for item in items):
        problems.append(Problem(
            path, number, "empty item in \"%s\" of %s" % (key, label),
            "separate items with a comma and a space, with no empty items", malformed=True))
        items = [item for item in items if item]
    seen = set()
    for item in items:
        if item in seen:
            problems.append(Problem(
                path, number, "\"%s\" is listed twice in \"%s\" of %s" % (item, key, label),
                "list each item once", malformed=True))
        seen.add(item)
    return items


def _source(value: str, number: int, path: str, label: str, problems):
    m = OWNER_SOURCE_RE.match(value)
    if m:
        if not valid_date(m.group(1)):
            problems.append(Problem(
                path, number, "source date \"%s\" of %s is not a valid YYYY-MM-DD date" % (m.group(1), label),
                "write the source as 'owner YYYY-MM-DD'", malformed=True))
        return
    if not DECISION_PATH_RE.match(value):
        problems.append(Problem(
            path, number, "source \"%s\" of %s is neither 'owner YYYY-MM-DD' nor a decision path" % (value, label),
            "write 'owner YYYY-MM-DD' or 'decisions/NNNN-slug.md'", malformed=True))


def term_from_raw(raw: RawEntry):
    label = "term[%s]" % raw.inner
    problems = []
    if not TERM_NAME_RE.match(raw.inner):
        problems.append(Problem(
            raw.file, raw.line, "term name \"%s\" must be letters and digits, joined by single spaces, hyphens, or dots" % raw.inner,
            "rename the term inside the brackets", malformed=True))
    values, more = _collect(raw, TERM_KEYS, label)
    problems += more
    term = Term(raw.inner, raw.file, raw.line, body=raw.body, fields=raw.fields)
    for value, number in values.get("status", [])[:1]:
        if value not in TERM_STATUSES:
            problems.append(Problem(
                raw.file, number, "status \"%s\" of %s is not ruled or proposed" % (value, label),
                "write 'ruled' when the owner chose the name, 'proposed' otherwise", malformed=True))
        term.status = value
    for value, number in values.get("since", [])[:1]:
        if not valid_date(value):
            problems.append(Problem(
                raw.file, number, "since \"%s\" of %s is not a valid YYYY-MM-DD date" % (value, label),
                "write the date the name took effect as YYYY-MM-DD", malformed=True))
        term.since = value
    for value, number in values.get("source", [])[:1]:
        _source(value, number, raw.file, label, problems)
        term.source = (value, number)
    seen = set()
    for value, number in values.get("was", []):
        if not RETIRED_NAME_RE.match(value):
            problems.append(Problem(
                raw.file, number, "retired name \"%s\" of %s must be one lowercase word" % (value, label),
                "write one 'was:' field per retired word, in lowercase letters only", malformed=True))
        elif value in seen:
            problems.append(Problem(
                raw.file, number, "retired name \"%s\" is listed twice in %s" % (value, label),
                "keep one 'was: %s' field" % value, malformed=True))
        seen.add(value)
        term.was.append((value, number))
    for value, _ in values.get("kept", [])[:1]:
        term.kept = value
    for value, number in values.get("never", [])[:1]:
        term.never = _comma_list(value, number, raw.file, label, "never", problems)
    for value, number in values.get("ignore", []):
        try:
            re.compile(value)
        except re.error as err:
            problems.append(Problem(
                raw.file, number, "ignore pattern of %s does not compile: %s" % (label, err),
                "fix the regular expression; inline flags such as (?i) go at the start", malformed=True))
        term.ignore.append((value, number))
    term.note = [value for value, _ in values.get("note", [])]
    return term, problems


def statement_from_raw(raw: RawEntry):
    label = "spec[%s]" % raw.inner
    problems = []
    parsed, reason = parse_marker_id(raw.inner)
    if parsed is None:
        problems.append(Problem(raw.file, raw.line, reason, "rename the statement inside the brackets", malformed=True))
        parsed = (raw.inner, 1)
    stmt = Statement(parsed[0], parsed[1], raw.file, raw.line, body=raw.body, fields=raw.fields)
    values, more = _collect(raw, STATEMENT_KEYS, label)
    problems += more
    for value, number in values.get("status", [])[:1]:
        if value not in STATEMENT_STATUSES:
            problems.append(Problem(
                raw.file, number, "status \"%s\" of %s is not accepted, proposed, or retired" % (value, label),
                "write 'accepted', 'proposed', or 'retired'", malformed=True))
        stmt.status = value
    for value, number in values.get("source", [])[:1]:
        _source(value, number, raw.file, label, problems)
        stmt.source = (value, number)
    for value, number in values.get("applies", [])[:1]:
        stmt.applies = _comma_list(value, number, raw.file, label, "applies", problems)
        stmt.applies_line = number
        for item in stmt.applies:
            if not COMPONENT_RE.match(item):
                problems.append(Problem(
                    raw.file, number, "component \"%s\" in %s is not a component name" % (item, label),
                    "use component names from components.json", malformed=True))
    for value, number in values.get("evidence", [])[:1]:
        items = _comma_list(value, number, raw.file, label, "evidence", problems)
        if "none" in items and len(items) > 1:
            problems.append(Problem(
                raw.file, number, "'none' is combined with other evidence kinds in %s" % label,
                "write either 'none' alone or a list of kinds", malformed=True))
        for item in items:
            if item != "none" and item not in EVIDENCE_KINDS:
                problems.append(Problem(
                    raw.file, number, "unknown evidence kind \"%s\" in %s" % (item, label),
                    "use %s, or the single word none" % ", ".join(EVIDENCE_KINDS), malformed=True))
        stmt.evidence = items
    for value, number in values.get("critical", [])[:1]:
        if value != "yes":
            problems.append(Problem(
                raw.file, number, "critical \"%s\" of %s must be 'yes'" % (value, label),
                "write '- critical: yes' or remove the field", malformed=True))
        stmt.critical = True
    seen = set()
    for value, number in values.get("was", []):
        if not ID_RE.match(value):
            problems.append(Problem(
                raw.file, number, "former id \"%s\" of %s is not a valid id" % (value, label),
                "write the former id without a version suffix", malformed=True))
        elif value in seen:
            problems.append(Problem(
                raw.file, number, "former id \"%s\" is listed twice in %s" % (value, label),
                "keep one 'was: %s' field" % value, malformed=True))
        seen.add(value)
        stmt.was.append((value, number))
    for value, number in values.get("replaced-by", [])[:1]:
        if not ID_RE.match(value):
            problems.append(Problem(
                raw.file, number, "replaced-by \"%s\" of %s is not a valid id" % (value, label),
                "write the id that took over, without a version suffix", malformed=True))
        stmt.replaced_by = (value, number)
    stmt.note = [value for value, _ in values.get("note", [])]
    return stmt, problems


def parse_terms(path: str, text: str):
    entries, problems = split_entries(path, text, "term")
    terms = []
    for raw in entries:
        term, more = term_from_raw(raw)
        terms.append(term)
        problems += more
    return terms, problems


def parse_statements(path: str, text: str):
    entries, problems = split_entries(path, text, "spec")
    statements = []
    for raw in entries:
        stmt, more = statement_from_raw(raw)
        statements.append(stmt)
        problems += more
    return statements, problems


DECISION_SECTIONS = ["Status", "Context", "Decision", "Alternatives", "Consequences"]
DECISION_STATUS_RE = re.compile(r"^(proposed|accepted|superseded by (\d{4}))$")


@dataclass
class Decision:
    number: str
    file: str
    title: str = ""
    status: str = ""
    status_line: int = 0
    superseded_by: str = ""


def parse_decision(path: str, name: str, text: str):
    """Check one decision record's headings and status. path is repository-relative."""
    problems = []
    m = DECISION_FILE_RE.match(name)
    if not m:
        return None, [Problem(
            path, 1, "decision file name \"%s\" is not NNNN-slug.md" % name,
            "rename it to a four-digit number and a lowercase hyphenated slug, such as 0004-fuel-limits.md",
            malformed=True)]
    decision = Decision(m.group(1), path)
    headings = []
    fence = False
    lines = text.split("\n")
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```") or line.lstrip().startswith("~~~"):
            fence = not fence
            continue
        if fence:
            continue
        h = re.match(r"^(#{1,6})[ \t]+(.*?)[ \t#]*$", line)
        if h and len(h.group(1)) <= 2:
            headings.append((len(h.group(1)), h.group(2), number))
    if not headings or headings[0][0] != 1:
        problems.append(Problem(
            path, 1, "decision record does not start with a '# NNNN. Title' heading",
            "make the first heading '# %s. Title'" % decision.number))
    else:
        title = headings[0][1]
        t = re.match(r"^(\d{4})\. (\S.*)$", title)
        if not t or t.group(1) != decision.number:
            problems.append(Problem(
                path, headings[0][2], "title \"%s\" does not read '%s. Title'" % (title, decision.number),
                "start the title with the file's number, a period, and a space"))
        else:
            decision.title = t.group(2)
    extra_titles = [h for h in headings[1:] if h[0] == 1]
    for h in extra_titles:
        problems.append(Problem(
            path, h[2], "second level-1 heading \"%s\" in a decision record" % h[1],
            "keep one '#' title; use '##' for the sections"))
    sections = [(h[1], h[2]) for h in headings if h[0] == 2]
    names = [s for s, _ in sections]
    if names != DECISION_SECTIONS:
        where = sections[0][1] if sections else 1
        for (got, line), want in zip(sections, DECISION_SECTIONS):
            if got != want:
                where = line
                break
        problems.append(Problem(
            path, where, "sections are %s; a decision record needs %s in that order" % (
                ", ".join(names) or "missing", ", ".join(DECISION_SECTIONS)),
            "use exactly these '##' headings, in this order: %s" % ", ".join(DECISION_SECTIONS)))
    status_at = [line for s, line in sections if s == "Status"]
    if status_at:
        start = status_at[0]
        value = ""
        value_line = start
        for number in range(start + 1, len(lines) + 1):
            line = lines[number - 1].strip()
            if line.startswith("#"):
                break
            if line:
                value, value_line = line, number
                break
        sm = DECISION_STATUS_RE.match(value)
        if not sm:
            problems.append(Problem(
                path, value_line, "status \"%s\" is not proposed, accepted, or superseded by NNNN" % value,
                "write one of: proposed, accepted, superseded by NNNN"))
        else:
            decision.status = value
            decision.status_line = value_line
            decision.superseded_by = sm.group(2) or ""
    return decision, problems


def parse_components(path: str, text: str):
    """Return ({name: {"is": str, "repositories": [..]}}, [areas], problems)."""
    try:
        data = json.loads(text)
    except ValueError as err:
        line = getattr(err, "lineno", 1)
        return {}, [], [Problem(path, line, "not valid JSON: %s" % err, "fix the JSON syntax", malformed=True)]
    except RecursionError:
        return {}, [], [Problem(path, 1, "nests too deeply to read", "fix the JSON structure", malformed=True)]
    problems = []
    if not isinstance(data, dict):
        return {}, [], [Problem(path, 1, "top level is not an object", 'write {"components": {...}, "areas": [...]}', malformed=True)]
    for key in data:
        if key not in ("components", "areas"):
            problems.append(Problem(
                path, _line(text, key), "unknown key \"%s\"" % key, "use only 'components' and 'areas'", malformed=True))
    components = {}
    raw = data.get("components")
    if not isinstance(raw, dict) or not raw:
        problems.append(Problem(path, _line(text, "components"), "'components' is missing or not a non-empty object",
                                'write "components": {"name": {"repositories": [...], "is": "..."}}', malformed=True))
        raw = {}
    for name, value in raw.items():
        line = _line(text, name)
        if not COMPONENT_RE.match(name):
            problems.append(Problem(path, line, "component name \"%s\" is not lowercase letters, digits, and hyphens" % name,
                                    "rename the component", malformed=True))
        if not isinstance(value, dict):
            problems.append(Problem(path, line, "component \"%s\" is not an object" % name,
                                    'write {"repositories": [...], "is": "..."}', malformed=True))
            continue
        for key in value:
            if key not in ("repositories", "is"):
                problems.append(Problem(path, line, "unknown key \"%s\" in component \"%s\"" % (key, name),
                                        "use only 'repositories' and 'is'", malformed=True))
        repos = value.get("repositories")
        if (not isinstance(repos, list) or not repos
                or not all(isinstance(r, str) and REPOSITORY_RE.match(r) for r in repos)):
            problems.append(Problem(path, line, "component \"%s\" needs 'repositories': a non-empty list of org/name" % name,
                                    'write "repositories": ["org/name"]', malformed=True))
            repos = []
        what = value.get("is")
        if not isinstance(what, str) or not what.strip():
            problems.append(Problem(path, line, "component \"%s\" needs 'is': a short description" % name,
                                    'write "is": "what the component is"', malformed=True))
            what = ""
        components[name] = {"is": what, "repositories": list(repos)}
    areas = data.get("areas", [])
    if not isinstance(areas, list) or not all(isinstance(a, str) for a in areas):
        problems.append(Problem(path, _line(text, "areas"), "'areas' is not a list of strings",
                                'write "areas": ["naming", ...]', malformed=True))
        areas = []
    seen = set()
    for area in areas:
        if not SEGMENT_RE.match(area):
            problems.append(Problem(path, _line(text, area), "area \"%s\" is not an id segment" % area,
                                    "use lowercase letters, digits, and single hyphens", malformed=True))
        if area in seen:
            problems.append(Problem(path, _line(text, area), "area \"%s\" is listed twice" % area,
                                    "list each area once", malformed=True))
        seen.add(area)
    return components, list(areas), problems


def _line(text: str, needle: str) -> int:
    from .problems import json_line

    return json_line(text, needle)
