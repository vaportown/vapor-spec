# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Apply the action's ledger policy to the product check from its pinned revision."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def retired(index):
    return {old for term in index["terms"].values() if term["status"] == "ruled"
            for old in term["was"]}


def count(value):
    return type(value) is int and value >= 0


def check_summary(summary, ledger, items):
    index = Path(".spec/index.json").read_bytes()
    names = summary["names"]
    if (summary["pinned"]["sha256"] != hashlib.sha256(index).hexdigest()
            or not count(summary["files"])
            or not isinstance(names, dict) or set(names) != retired(json.loads(index))):
        raise ValueError("incomplete product summary")
    lower = set()
    for name, row in names.items():
        limit = row["ledger"]
        if (not count(row["count"]) or not count(row["excepted"])
                or (summary["files"] == 0 and (row["count"] or row["excepted"]))
                or not (limit is None or count(limit))
                or limit != ledger.get("names", {}).get(name)):
            raise ValueError(f"inconsistent counts for {name}")
        if row["count"] > (limit or 0):
            raise ValueError(f"unreported increase for {name}")
        if row["count"] < (limit or 0):
            lower.add(name)
    if lower != {item["name"] for item in items if item["kind"] == "below-ledger"}:
        raise ValueError("retired name counts disagree with the findings")


def check_base(base, ledger, items):
    # Older pins skip both comparisons when the optional names map is absent.
    # Resolve the base once and read only data blobs. A first pin has no floor.
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", base + "^{commit}"],
        text=True).strip()
    files = subprocess.check_output(["git", "ls-tree", "--name-only", "-z", revision, "--",
                                     ".spec/lock.json", ".spec/index.json", ".spec/ledger.json"])
    if not files:
        return True
    previous = json.loads(subprocess.check_output(["git", "show", revision + ":.spec/ledger.json"]))
    index = json.loads(subprocess.check_output(["git", "show", revision + ":.spec/index.json"]))
    names = previous.get("names", {})
    verified = previous.get("verified", [])
    if (not isinstance(names, dict) or not all(map(count, names.values()))
            or not isinstance(verified, list) or not all(isinstance(v, str) for v in verified)):
        raise ValueError("invalid base ledger")
    ok = True
    reported = {item["id"] for item in items
                if item["kind"] == "review" and item["what"] == "verified"}
    for statement in sorted(set(verified) - set(ledger.get("verified", [])) - reported):
        print(f"  {statement} left the verified list since {base}.")
        ok = False
    for name in sorted(retired(index)):
        before = names.get(name, 0)
        after = ledger.get("names", {}).get(name, 0)
        if after > before:
            print(f"  Ledger count for {name} rose from {before} to {after} since {base}.")
            ok = False
    return ok


def check(checker, commit, base):
    command = [sys.executable, "-I", checker, "check", "--json"]
    if base:
        command.extend(["--diff-base", base])
    result = subprocess.run(command, stdout=subprocess.PIPE)
    if result.returncode:
        sys.stdout.buffer.write(result.stdout)
        return result.returncode
    try:
        report = json.loads(result.stdout)
        items = report["report"]
        summary = report["summary"]
        if (report["mode"] != "product" or report["ok"] is not True
                or type(report["exit"]) is not int or report["exit"] != 0
                or report["errors"] != [] or summary["pinned"]["commit"] != commit
                or not isinstance(items, list)
                or any(not isinstance(item["kind"], str) or not isinstance(item["message"], str)
                       or (item["kind"] == "review" and not isinstance(item["what"], str))
                       for item in items)):
            raise ValueError("unexpected product result")
        ledger = json.loads(Path(".spec/ledger.json").read_bytes())
        check_summary(summary, ledger, items)
        lost = bool(base) and not check_base(base, ledger, items)
    except (AttributeError, KeyError, OSError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Cannot check the ledger with this pinned report ({error}).", file=sys.stderr)
        return 2

    record = False
    other = Counter()
    for item in items:
        if item["kind"] in ("newly-verified", "below-ledger"):
            record = True
        elif item["kind"] == "review":
            lost |= item["what"] == "verified"
        else:
            other[item["kind"]] += 1
            continue
        print("  " + item["message"])
    print(f"Product uses spec {commit[:12]}.")
    if other:
        print("Other findings from cumulus spec check --all")
        for kind, count in sorted(other.items()):
            print(f"  {kind}  {count}")
    if record:
        print("Stage the changed files, run cumulus spec ledger --tighten, and review .spec/ledger.json.")
    if lost:
        print("Restore the base ledger limits, verified statements, and their evidence.")
    return int(record or lost)


if __name__ == "__main__":
    sys.exit(check(*sys.argv[1:]))
