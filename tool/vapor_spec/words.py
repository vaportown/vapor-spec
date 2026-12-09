# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""The word splitter behind the name check.

Rules, each covered by a test:

- A run of letters and digits is one token. Every other character separates
  tokens: spaces, underscores, hyphens, dots, slashes, and punctuation.
- Inside a token, a word ends where lowercase turns to uppercase
  (`accountRecord`), where letters meet digits (`account2`), and before the
  last capital of an uppercase run that starts a capitalized word (`HTTPServer`
  gives `http` and `server`).
- An uppercase run followed only by `s` or `es` is one plural word
  (`IDs`, `ACCOUNTs`).
- A word matches a retired name when it equals the name, or the name plus `s`
  or `es`. Nothing else matches: `accountant`, `accounting`, `multitask`, and
  `subtasks` are words of their own and never count. `MultiTask` and
  `sub_tasks` split, so they count once for `task`.
"""

from __future__ import annotations

import re

TOKEN_RE = re.compile(r"[^\W_]+")
IDENT_RE = re.compile(r"\w+")


def _lower(ch: str) -> bool:
    # Uncased letters, such as CJK characters, behave as lowercase.
    return ch.isalpha() and not ch.isupper()


def split_token(token: str):
    """Yield (start, end) of each word inside one letters-and-digits token."""
    n = len(token)
    i = 0
    while i < n:
        c = token[i]
        j = i + 1
        if c.isdigit():
            while j < n and token[j].isdigit():
                j += 1
        elif c.isupper():
            while j < n and token[j].isupper():
                j += 1
            if j < n and _lower(token[j]):
                if j - i == 1:
                    while j < n and _lower(token[j]):
                        j += 1
                else:
                    k = j
                    while k < n and _lower(token[k]):
                        k += 1
                    if token[j:k] in ("s", "es"):
                        j = k
                    else:
                        j -= 1
        else:
            while j < n and _lower(token[j]):
                j += 1
        yield i, j
        i = j


def words(text: str, start: int = 0, end: int = None):
    """Yield (word in lowercase, start, end) for every word of text[start:end]."""
    for m in TOKEN_RE.finditer(text, start, len(text) if end is None else end):
        token = m.group(0)
        base = m.start()
        for a, b in split_token(token):
            yield token[a:b].lower(), base + a, base + b


def word_list(text: str):
    return [w for w, _, _ in words(text)]


def matches(word: str, name: str) -> bool:
    """True when a lowercase word is the name or its plural."""
    if word == name:
        return True
    if word.startswith(name):
        rest = word[len(name):]
        return rest in ("s", "es")
    return False


def token_bounds(text: str, pos: int):
    """The letters-and-digits token around position pos."""
    a = pos
    while a > 0 and text[a - 1].isalnum():
        a -= 1
    b = pos
    n = len(text)
    while b < n and text[b].isalnum():
        b += 1
    return a, b


def identifier_at(text: str, start: int, end: int) -> str:
    """The identifier (letters, digits, and underscores) holding text[start:end]."""
    a = start
    while a > 0 and (text[a - 1].isalnum() or text[a - 1] == "_"):
        a -= 1
    b = end
    n = len(text)
    while b < n and (text[b].isalnum() or text[b] == "_"):
        b += 1
    return text[a:b]


_QUOTED = [re.compile(r'"[^"]*"'), re.compile("“[^”]*”")]


def blank_quotes(text: str) -> str:
    """Replace quoted spans with spaces, keeping newlines and offsets."""

    def blank(m):
        return "".join("\n" if ch == "\n" else " " for ch in m.group(0))

    for pattern in _QUOTED:
        text = pattern.sub(blank, text)
    return text


def plural(word: str) -> str:
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es"
    return word + "s"


def suggest(identifier: str, old: str, new: str) -> str:
    """Rename every word `old` in an identifier to `new`, keeping its case and plural.

    Returns "" when the new name has spaces or hyphens, since no single
    identifier spelling follows from it.
    """
    if not re.match(r"^[a-z0-9]+$", new):
        return ""
    out = []
    last = 0
    for word, a, b in words(identifier):
        if not matches(word, old):
            continue
        original = identifier[a:b]
        replacement = new if word == old else plural(new)
        stem = original[: len(old)]
        if original.isupper() or (stem.isupper() and len(stem) > 1):
            replacement = replacement.upper()
        elif original[0].isupper():
            replacement = replacement[0].upper() + replacement[1:]
        out.append(identifier[last:a])
        out.append(replacement)
        last = b
    out.append(identifier[last:])
    return "".join(out)
