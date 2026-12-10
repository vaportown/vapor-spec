# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""List a repository's text files and find markers, retired names, and refused synonyms.

Which files are read:

- In a git work tree, the files `git ls-files --cached --others --exclude-standard`
  lists, so anything `.gitignore` covers is never opened. Elsewhere, a walk of
  the directory.
- Never a path inside `.git` or `.spec`, a symbolic link, a file over
  MAX_BYTES, or a binary file (a NUL byte in its first 8 KiB).
- Text is decoded as UTF-8; bytes that do not decode become U+FFFD.
- The name of every selected file and directory is counted too, at line 0.
"""

from __future__ import annotations

import bisect
import itertools
import os
import re
import subprocess
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .parse import ID_RE
from .words import identifier_at, matches, split_token, token_bounds, words

MAX_BYTES = 2 * 1024 * 1024
SNIFF_BYTES = 8192
SKIP_DIRS = frozenset((".git", ".spec"))

# A marker is spec[verb id] or spec[verb id+N]. The verb must be one of three
# words followed by a space, so code such as spec[key] or spec["name"] is never
# taken for a marker. No letter of any script, digit, or underscore may come
# right before it.
MARKER_RE = re.compile(r"(?<!\w)spec\[(impl|verify|ref) ([^\]\n]*)\]")


def git_files(root: str, untracked: bool = True) -> Optional[List[str]]:
    """Paths from git, relative to root, or None when root is not in a work tree.

    With untracked set, files git does not track yet and does not ignore are
    listed too.
    """
    try:
        probe = subprocess.run(
            ["git", "-C", root, "rev-parse", "--is-inside-work-tree"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    except OSError:
        return None
    if probe.returncode != 0 or probe.stdout.strip() != b"true":
        return None
    out = subprocess.run(
        ["git", "-C", root, "-c", "core.quotepath=off", "ls-files", "-z", "--cached"]
        + (["--others", "--exclude-standard"] if untracked else []),
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    if out.returncode != 0:
        return None
    paths = sorted({p for p in out.stdout.decode("utf-8", "surrogateescape").split("\0") if p})
    return paths


def walk_files(root: str) -> List[str]:
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel = os.path.relpath(dirpath, root)
        for name in filenames:
            path = name if rel == "." else os.path.join(rel, name)
            found.append(path.replace(os.sep, "/"))
    return sorted(found)


def list_files(root: str, untracked: bool = True) -> List[str]:
    paths = git_files(root, untracked)
    if paths is None:
        paths = walk_files(root)
    return [p for p in paths if not (set(p.split("/")) & SKIP_DIRS)]


class Glob:
    """A path or glob relative to the repository root.

    `*` matches within one path segment, `?` matches one character, and `**`
    matches any number of segments. A pattern also matches everything under a
    directory it matches, so `crates` covers `crates/a/b.rs`. Patterns are
    anchored at the root: `CHANGELOG.md` matches only the root file.
    """

    def __init__(self, pattern: str):
        self.pattern = pattern
        p = pattern.strip()
        while p.startswith("./"):
            p = p[2:]
        p = p.rstrip("/")
        out = []
        i = 0
        while i < len(p):
            if p.startswith("**/", i):
                out.append("(?:.*/)?")
                i += 3
            elif p.startswith("**", i):
                out.append(".*")
                i += 2
            elif p[i] == "*":
                out.append("[^/]*")
                i += 1
            elif p[i] == "?":
                out.append("[^/]")
                i += 1
            else:
                out.append(re.escape(p[i]))
                i += 1
        self.regex = re.compile("".join(out))

    def matches(self, path: str) -> bool:
        parts = path.rstrip("/").split("/")
        for k in range(1, len(parts) + 1):
            if self.regex.fullmatch("/".join(parts[:k])):
                return True
        return False


def bad_pattern(pattern) -> str:
    """Why a scan or exception pattern is unusable, or ''."""
    if not isinstance(pattern, str) or not pattern.strip():
        return "is empty"
    if pattern.startswith("/") or re.match(r"^[A-Za-z]:", pattern):
        return "is absolute"
    if ".." in pattern.split("/"):
        return "leaves the repository"
    return ""


def select(paths: List[str], include: Optional[List[str]], exclude: List[str]) -> List[str]:
    inc = [Glob(p) for p in include] if include is not None else None
    exc = [Glob(p) for p in exclude]
    chosen = []
    for path in paths:
        if inc is not None and not any(g.matches(path) for g in inc):
            continue
        if any(g.matches(path) for g in exc):
            continue
        chosen.append(path)
    return chosen


def read_text(root: str, path: str):
    """Return (text, skip reason). Skip reason is '' when the file was read."""
    full = os.path.join(root, path)
    if os.path.islink(full):
        return None, "link"
    try:
        size = os.path.getsize(full)
    except OSError:
        return None, "missing"
    if not os.path.isfile(full):
        return None, "missing"
    if size > MAX_BYTES:
        return None, "large"
    try:
        with open(full, "rb") as f:
            data = f.read()
    except OSError:
        return None, "missing"
    if b"\0" in data[:SNIFF_BYTES]:
        return None, "binary"
    return data.decode("utf-8", "replace"), ""


@dataclass
class NameRule:
    name: str  # the retired word
    term: str  # the canonical term
    since: str
    kept: Optional[str]
    ignore: List[re.Pattern]


@dataclass
class Occurrence:
    name: str
    path: str
    line: int
    identifier: str


@dataclass
class Marker:
    verb: str
    inner: str
    path: str
    line: int


@dataclass
class ScanResult:
    files: int = 0
    skipped: Dict[str, List[str]] = field(default_factory=dict)
    occurrences: List[Occurrence] = field(default_factory=list)
    excepted: Dict[str, int] = field(default_factory=dict)
    exceptions_used: set = field(default_factory=set)
    markers: List[Marker] = field(default_factory=list)
    synonyms: Dict[Tuple[str, str], List[Tuple[str, int]]] = field(default_factory=dict)


class Scanner:
    def __init__(self, rules: List[NameRule], synonyms: List[Tuple[str, str]],
                 exceptions: List[Tuple[str, Glob]]):
        self.rules = {r.name: r for r in rules}
        # Single-word synonyms keyed by word; multi-word ones keyed by first word.
        self.single: Dict[str, List[Tuple[str, str]]] = {}
        self.multi: Dict[str, List[Tuple[str, str, List[str]]]] = {}
        for term, phrase in synonyms:
            parts = [w for w, _, _ in words(phrase)]
            if not parts:
                continue
            if len(parts) == 1:
                self.single.setdefault(parts[0], []).append((term, phrase))
            else:
                self.multi.setdefault(parts[0], []).append((term, phrase, parts))
        self.longest = max([len(p) for entries in self.multi.values() for _, _, p in entries] or [0])
        self.exceptions = exceptions
        firsts = set(self.rules) | set(self.single) | set(self.multi)
        self.candidates = None
        self.candidates_folded = None
        if firsts:
            alternation = "|".join(re.escape(w) for w in sorted(firsts, key=lambda w: (-len(w), w)))
            self.candidates = re.compile(alternation, re.IGNORECASE)
            # Every candidate is lowercase, so a search of a lowercased copy
            # finds the same places faster, as long as lowercasing keeps every
            # offset (it does unless the text holds a letter such as U+0130).
            self.candidates_folded = re.compile(alternation)

    def scan(self, root: str, paths: List[str]) -> ScanResult:
        result = ScanResult()
        for path in paths:
            text, skip = read_text(root, path)
            if skip:
                if skip in ("large", "binary", "link"):
                    result.skipped.setdefault(skip, []).append(path)
                continue
            result.files += 1
            self.scan_text(path, text, result)
        self.scan_paths(paths, result)
        return result

    def _excepted(self, name: str, path: str, result: ScanResult) -> bool:
        hit = False
        for i, (ex_name, glob) in enumerate(self.exceptions):
            if ex_name == name and glob.matches(path):
                result.exceptions_used.add(i)
                hit = True
        return hit

    def _record(self, rule: "NameRule", path: str, line: int, identifier: str, result: ScanResult) -> None:
        if self._excepted(rule.name, path, result):
            result.excepted[rule.name] = result.excepted.get(rule.name, 0) + 1
        else:
            result.occurrences.append(Occurrence(rule.name, path, line, identifier))

    def scan_paths(self, paths: List[str], result: ScanResult) -> None:
        """Count retired names in the names of the files and directories listed."""
        if not self.rules:
            return
        items = set()
        for path in paths:
            parts = path.split("/")
            for k in range(1, len(parts)):
                items.add("/".join(parts[:k]) + "/")
            items.add(path)
        for item in sorted(items):
            name = item.rstrip("/").rsplit("/", 1)[-1]
            for word, a, b in words(name):
                hit = self._retired(word)
                if hit is None or _inside_match(hit.ignore, name, a, b):
                    continue
                self._record(hit, item, 0, name, result)

    def scan_text(self, path: str, text: str, result: ScanResult) -> None:
        has_marker = "spec[" in text
        search_text, candidates = text, self.candidates
        if candidates is not None:
            folded = text.lower()
            if len(folded) == len(text):
                search_text, candidates = folded, self.candidates_folded
        first = candidates.search(search_text) if candidates is not None else None
        if not has_marker and first is None:
            return
        newlines = [m.start() for m in re.finditer("\n", text)]

        def line_of(pos):
            return bisect.bisect_left(newlines, pos) + 1

        def line_span(number):
            start = newlines[number - 2] + 1 if number > 1 else 0
            end = newlines[number - 1] if number - 1 < len(newlines) else len(text)
            return start, end

        if has_marker:
            for m in MARKER_RE.finditer(text):
                result.markers.append(Marker(m.group(1), m.group(2), path, line_of(m.start())))
        if first is None:
            return
        ignore_spans: Dict[Tuple[int, str], List[Tuple[int, int]]] = {}
        seen_tokens = set()
        pos = first.start()
        while True:
            m = candidates.search(search_text, pos)
            if m is None:
                break
            a, b = token_bounds(text, m.start())
            pos = max(b, m.end())
            if a in seen_tokens:
                continue
            seen_tokens.add(a)
            token = text[a:b]
            for wa, wb in split_token(token):
                word = token[wa:wb].lower()
                start = a + wa
                hit = self._retired(word)
                if hit is not None:
                    number = line_of(start)
                    key = (number, hit.name)
                    s, e = line_span(number)
                    if key not in ignore_spans:
                        line = text[s:e].rstrip("\r")
                        ignore_spans[key] = [(x.start(), x.end()) for p in hit.ignore
                                             for x in p.finditer(line) if x.end() > x.start()]
                    inside = any(ms <= start - s and a + wb - s <= me for ms, me in ignore_spans[key])
                    if not inside:
                        self._record(hit, path, number, identifier_at(text, start, a + wb), result)
                for term, phrase in self.single.get(word, ()) or self._plural_single(word):
                    result.synonyms.setdefault((term, phrase), []).append((path, line_of(start)))
                multi = self.multi.get(word)
                if multi:
                    number = line_of(start)
                    _, e = line_span(number)
                    # Read only as many words as the longest phrase holds, so a
                    # long line costs time in proportion to its length.
                    following = [w for w, _, _ in itertools.islice(words(text, start, e), self.longest)]
                    for term, phrase, parts in multi:
                        if len(following) >= len(parts) and all(
                                matches(following[k], parts[k]) for k in range(len(parts))):
                            result.synonyms.setdefault((term, phrase), []).append((path, number))

    def _retired(self, word: str) -> Optional[NameRule]:
        rule = self.rules.get(word)
        if rule is not None:
            return rule
        for cut in (1, 2):
            stem = word[:-cut]
            if word.endswith("s" if cut == 1 else "es"):
                rule = self.rules.get(stem)
                if rule is not None:
                    return rule
        return None

    def _plural_single(self, word: str):
        for cut, suffix in ((1, "s"), (2, "es")):
            if word.endswith(suffix) and word[:-cut] in self.single:
                return self.single[word[:-cut]]
        return ()


def _inside_match(patterns, text: str, a: int, b: int) -> bool:
    """True when a match of one of the patterns covers text[a:b]."""
    for p in patterns:
        for x in p.finditer(text):
            if x.start() <= a and b <= x.end() and x.end() > x.start():
                return True
    return False


_ESCAPES = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}


def git_path(text: str) -> str:
    """A path as git prints it in a diff header: bare, or C-quoted in double quotes."""
    if not (text.startswith('"') and text.endswith('"') and len(text) >= 2):
        return text
    inner = text[1:-1]
    out = bytearray()
    i = 0
    while i < len(inner):
        ch = inner[i]
        if ch == "\\" and i + 1 < len(inner):
            nxt = inner[i + 1]
            if nxt in _ESCAPES:
                out.append(_ESCAPES[nxt])
                i += 2
                continue
            if re.match(r"[0-7]{3}", inner[i + 1:i + 4]):
                out.append(int(inner[i + 1:i + 4], 8))
                i += 4
                continue
        out += ch.encode("utf-8", "surrogateescape")
        i += 1
    return out.decode("utf-8", "surrogateescape")


def _header_path(text: str, prefix: str) -> Optional[str]:
    # git ends a name that holds a space with a tab in ---/+++ lines.
    path = git_path(text[:-1] if text.endswith("\t") else text)
    return path[len(prefix):] if path.startswith(prefix) else None


def added_lines(root: str, ref: str):
    """{path: set(line numbers)} for lines the working tree adds relative to ref.

    Line 0 stands for the path itself and is in the set of a new or renamed file.
    """
    proc = subprocess.run(
        ["git", "-C", root, "-c", "core.quotepath=off", "diff", "--no-color", "--no-ext-diff",
         "--unified=0", "--relative", ref, "--"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        lines = proc.stderr.decode("utf-8", "replace").strip().splitlines()
        return None, lines[0] if lines else "git exited with code %d" % proc.returncode
    added: Dict[str, set] = {}
    path = None
    line = 0
    new_file = False
    for raw in proc.stdout.decode("utf-8", "surrogateescape").split("\n"):
        if raw.startswith("diff --git "):
            path, new_file = None, False
            continue
        if raw.startswith("new file mode") or raw.startswith("copy to ") or raw.startswith("rename to "):
            new_file = True
            if not raw.startswith("new file mode"):
                target = git_path(raw.split(" ", 2)[2])
                added.setdefault(target, set()).add(0)
            continue
        if raw.startswith("+++ "):
            path = _header_path(raw[4:], "b/")
            if path is not None and new_file:
                added.setdefault(path, set()).add(0)
            continue
        if raw.startswith("@@"):
            m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", raw)
            line = int(m.group(1)) if m else 0
            continue
        if path is None:
            continue
        if raw.startswith("+"):
            added.setdefault(path, set()).add(line)
            line += 1
        elif raw.startswith(" "):
            line += 1
    # git diff leaves out untracked files; every line of one is added.
    others = subprocess.run(
        ["git", "-C", root, "-c", "core.quotepath=off", "ls-files", "-z", "--others", "--exclude-standard"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False)
    for rel in others.stdout.decode("utf-8", "surrogateescape").split("\0"):
        if rel:
            added[rel] = AllLines()
    return added, ""


class AllLines:
    """Stands in for the set of added lines of an untracked file."""

    def __contains__(self, line) -> bool:
        return True


def valid_marker_inner(inner: str) -> bool:
    ident = inner.partition("+")[0]
    return bool(ID_RE.match(ident))
