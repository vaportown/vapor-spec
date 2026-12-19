# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Apply the action's ledger policy to the product check from its pinned revision."""

from collections import Counter
import json
import subprocess
import sys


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
    except (KeyError, TypeError, ValueError) as error:
        print(f"Cannot check the ledger with this pinned report ({error}).", file=sys.stderr)
        return 2

    record = False
    lost = False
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
        print("Restore the verified statements from the base and their evidence.")
    return int(record or lost)


if __name__ == "__main__":
    sys.exit(check(*sys.argv[1:]))
