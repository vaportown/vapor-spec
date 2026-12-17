#!/usr/bin/env python3
# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Show which launch requirements still need component evidence in Cumulus."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STATES = ("verified", "implemented", "missing", "unpinned")

# A launch rule has one primary replay. The milestone in the index remains
# the only source of scope, priority and platform restrictions.
JOURNEYS = {
    "history": ("session.activity", "session.live.freshness", "session.summary", "session.timeline",
                "session.menu-bar.last-turn", "session.menu-bar.summaries",
                "summary.chapter", "summary.final", "summary.pending", "summary.reader", "summary.turn"),
    "media": ("summary.media", "markdown.client"),
    "navigation": ("session.grid", "session.menu-bar.opens-app", "list", "ui.focus",
                   "ui.navigation", "ui.settings", "ui.stats", "ui.terminal", "platform.launch"),
    "controls": ("session.live.menu", "session.live.phone", "session.live.window"),
    "missions": ("mission", "summary.mission"),
    "panel": ("app.panel", "field", "session.panel", "ui.panel"),
    "forum": ("forum",),
    "browser": ("view.browser",),
    "links": ("library",),
    "notes": ("app.notes",),
    "files": ("files",),
    "music": ("app.music",),
}


def primary_journey(name):
    matches = [key for key, prefixes in JOURNEYS.items()
               if any(name == prefix or name.startswith(prefix + ".") for prefix in prefixes)]
    if len(matches) != 1:
        raise ValueError(f"Expected one primary launch journey for {name}, found {matches}")
    return matches[0]


# A single Cumulus repository can supply several clients. Keep its rollup
# intact and show which markers actually live in each client's own targets.
CLIENT_PATHS = {
    "mac": ("Sources/VaporApp/", "Tests/VaporAppTests/"),
    "ios": ("Sources/VaporIOS/", "ios/"),
    "tui": ("crates/vapor-tui/",),
}


def client_markers(rollup, rule, client):
    roots = tuple(f"{repo['name']}:{prefix}" for repo in rollup.get("repositories", [])
                  if client in repo["components"] for prefix in CLIENT_PATHS[client])
    return sorted(marker for marker in rule.get("verify", []) if marker.startswith(roots))


def select(index, rollup, component=None, critical=False, journey=None):
    rows = {row["id"]: row for row in rollup["statements"]}
    selected = []
    for name, rule in sorted(index["statements"].items()):
        notes = [note for note in rule["note"] if note.startswith("Milestone MVP")]
        if not notes:
            continue
        match = re.fullmatch(r"Milestone MVP(?: \(([a-z-]+)\))?", notes[0])
        if not match or len(notes) != 1 or rule["status"] != "accepted":
            raise ValueError(f"Invalid launch scope for {name}")
        targets = [match[1]] if match[1] else rule["applies"]
        if not targets or not set(targets).issubset(rule["applies"]):
            raise ValueError(f"Invalid launch component for {name}")
        primary = primary_journey(name)
        if journey is not None and journey != primary:
            continue
        if critical and not rule["critical"]:
            continue
        for target in sorted(targets):
            if component is not None and target != component:
                continue
            state = rows.get(name, {}).get("components", {}).get(target)
            if state not in STATES:
                raise ValueError(f"Missing or unknown rollup state for {name} on {target}")
            result = dict(id=name, component=target, state=state, critical=rule["critical"], journey=primary)
            if target in CLIENT_PATHS:
                result["client_markers"] = client_markers(rollup, rows[name], target)
            selected.append(result)
    if not selected:
        raise ValueError("No matching launch requirements. Check the journey, component or --critical filter.")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", nargs="+", help="product checkouts with .spec pins")
    parser.add_argument("--component")
    parser.add_argument("--journey", choices=sorted(JOURNEYS), help="show only one primary launch journey")
    parser.add_argument("--critical", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--require-verified", action="store_true",
                        help="exit 1 for any selected pair without verification, including an unpinned component")
    parser.add_argument("--require-client-markers", action="store_true",
                        help="also require verification markers in the selected Mac, iOS and TUI targets")
    args = parser.parse_args()
    if args.require_client_markers and args.component and args.component not in CLIENT_PATHS:
        parser.error("--require-client-markers applies to mac, ios and tui")
    try:
        index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
        result = subprocess.run(["cumulus", "spec", "rollup", "--spec-root", str(ROOT),
                                 "--accepted", "--json", *args.repos], stdout=subprocess.PIPE,
                                check=True, timeout=180)
        rollup = json.loads(result.stdout)
        selected = select(index, rollup, args.component, args.critical, args.journey)
    except (OSError, subprocess.SubprocessError, KeyError, ValueError) as error:
        parser.error(str(error))
    gaps = [row for row in selected if row["state"] != "verified"]
    indirect = [row for row in selected if row["state"] == "verified" and row.get("client_markers") == []]
    if args.json:
        names = {row["id"] for row in selected}
        markers = {row["id"]: row["verify"] for row in rollup["statements"] if row["id"] in names}
        print(json.dumps(dict(repositories=rollup["repositories"], coverage=selected,
                              verification_markers=markers), sort_keys=True))
    else:
        print("Cumulus markers by requirement and component" + (f" for {args.journey}" if args.journey else ""))
        print("component", *STATES, sep="\t")
        for name in sorted({row["component"] for row in selected}):
            counts = Counter(row["state"] for row in selected if row["component"] == name)
            print(name, *(counts[state] for state in STATES), sep="\t")
        print(f"{len(gaps)} of {len(selected)} pairs need evidence. Run the client journeys separately.")
        for row in sorted(gaps, key=lambda r: (not r["critical"], r["id"], r["component"])):
            print("critical" if row["critical"] else "standard", row["id"], row["component"], row["state"], sep="\t")
        if indirect:
            print(f"{len(indirect)} verified pairs have no marker in the client target. Inspect the shared evidence.")
            for row in sorted(indirect, key=lambda r: (not r["critical"], r["id"], r["component"])):
                print("critical" if row["critical"] else "standard", row["id"], row["component"],
                      "no client marker", sep="\t")
        for repo in rollup["repositories"]:
            for note in repo["pin_drift"]:
                print(repo["name"], note, sep="\t")
    if args.require_client_markers:
        return int(bool(gaps or indirect))
    return int(args.require_verified and bool(gaps))


if __name__ == "__main__":
    sys.exit(main())
