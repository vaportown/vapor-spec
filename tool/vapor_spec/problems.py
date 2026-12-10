# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Problems the tool reports, and how they print."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Problem:
    """One error: where it is, what is wrong, and how to fix it.

    `malformed` marks a file the tool cannot read as the format requires.
    Those exit 2. Every other problem is a failed rule or gate and exits 1.
    """

    file: str
    line: int
    message: str
    fix: str
    detail: str = ""
    gate: str = ""
    malformed: bool = False

    def sort_key(self):
        return (self.file, self.line, self.gate, self.message)

    def text(self) -> str:
        out = ["%s:%d  %s" % (self.file, self.line, self.message)]
        if self.detail:
            out.append("  " + self.detail)
        out.append("  fix: " + self.fix)
        return "\n".join(out)

    def as_json(self) -> dict:
        data = {
            "file": self.file,
            "line": self.line,
            "message": self.message,
            "fix": self.fix,
            "malformed": self.malformed,
        }
        if self.detail:
            data["detail"] = self.detail
        if self.gate:
            data["gate"] = self.gate
        return data


class Fatal(Exception):
    """Stops a command with exit 2: wrong usage or a file the tool cannot read."""

    def __init__(self, problems):
        if isinstance(problems, Problem):
            problems = [problems]
        super().__init__("; ".join(p.message for p in problems))
        self.problems = list(problems)


def exit_code(problems) -> int:
    if not problems:
        return 0
    if any(p.malformed for p in problems):
        return 2
    return 1


def json_line(text: str, needle: str) -> int:
    """Line of the first `"needle"` in a JSON text, or 1. JSON has no positions."""
    quoted = '"%s"' % needle
    for number, line in enumerate(text.split("\n"), 1):
        if quoted in line:
            return number
    return 1
