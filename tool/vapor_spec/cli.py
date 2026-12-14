# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Command line for vapor-spec. Exit 0 pass, 1 a gate failed, 2 wrong usage or a malformed file."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import traceback
from typing import List, Optional

from . import __version__, platforms
from .check import (
    INDEX,
    check_product,
    is_product_repository,
    ledger_command,
    load_product,
    name_rules,
    renamed_to,
    require_lock,
    sync,
)
from .index import build_index, is_spec_repository, load_index_file, load_spec, render, validate_index
from .problems import Fatal, Problem, exit_code


def find_root(start: str):
    """Return (root, kind) for the nearest spec or product repository at or above start."""
    path = os.path.abspath(start)
    while True:
        if is_spec_repository(path):
            return path, "spec"
        if is_product_repository(path):
            return path, "product"
        parent = os.path.dirname(path)
        if parent == path:
            return None, None
        path = parent


def usage(message: str, fix: str) -> Fatal:
    return Fatal(Problem("<command line>", 1, message, fix, malformed=True))


def need(kind_wanted: str, cwd: str):
    root, kind = find_root(cwd)
    if root is None:
        raise usage("no spec repository or .spec directory here or above",
                    "run in the spec repository, or in a product repository after vapor-spec sync")
    if kind_wanted and kind != kind_wanted:
        where = "the spec repository" if kind_wanted == "spec" else "a product repository"
        raise usage("this command runs in %s" % where, "change to %s and run it again" % where)
    return root, kind


def current_index(root: str, kind: str) -> dict:
    """The index queries read: a fresh build in the spec repository, the pinned copy elsewhere."""
    if kind == "spec":
        spec = load_spec(root)
        malformed = [p for p in spec.problems if p.malformed]
        if malformed:
            raise Fatal(malformed)
        index, _ = build_index(spec)
        return index
    _, index = load_index_file(os.path.join(root, INDEX), INDEX)
    return index


def _read_baseline(root: str):
    path = os.path.join(root, "index.json")
    if not os.path.isfile(path):
        return None
    _, data = load_index_file(path, "index.json")
    return data


def _git_baseline(root: str, ref: str):
    proc = subprocess.run(["git", "-C", root, "show", "%s:index.json" % ref],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip()
        if "exists on disk, but not in" in err or "does not exist in" in err:
            return None
        first = err.splitlines()[0] if err else "git exited with code %d" % proc.returncode
        raise usage("cannot read index.json at \"%s\": %s" % (ref, first), "pass a commit or branch that exists")
    try:
        data = json.loads(proc.stdout.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError) as err:
        raise usage("index.json at \"%s\" is not valid JSON: %s" % (ref, err), "pass a commit whose index.json was built")
    return validate_index(data, "index.json@%s" % ref)


def spec_problems(root: str, editorial: bool = False, baseline_ref: Optional[str] = None):
    """Every rule of the spec repository. Returns (index, problems, report).

    The index is built against the on-disk index.json, which carries the
    editorial history of every build so far. With baseline_ref, the statements
    are also held to index.json at that ref, and the report lists what changed.
    """
    spec = load_spec(root)
    problems = list(spec.problems)
    on_disk = _read_baseline(root)
    index, more = build_index(spec, baseline=on_disk, editorial=editorial, recorded=on_disk)
    problems += more
    report: List[dict] = []
    if baseline_ref:
        old = _git_baseline(root, baseline_ref)
        _, more = build_index(spec, baseline=old, editorial=editorial, recorded=on_disk)
        seen = {(p.file, p.line, p.message) for p in problems}
        problems += [p for p in more if (p.file, p.line, p.message) not in seen]
        report = statement_changes(old, index, baseline_ref)
    return index, problems, report


def statement_changes(old: Optional[dict], new: dict, ref: str) -> List[dict]:
    """Report lines for statements whose wording or fields changed since ref."""
    if old is None:
        return []
    report = []
    base = old["statements"]
    for sid, stmt in sorted(new["statements"].items()):
        before, label = base.get(sid), sid
        if before is None:
            for former in stmt["was"]:
                if former in base:
                    before, label = base[former], "%s (was %s)" % (sid, former)
                    break
        if before is None:
            continue
        if before["version"] == stmt["version"] and before["hash"] != stmt["hash"]:
            report.append({"kind": "wording", "id": sid, "old": before["text"], "new": stmt["text"],
                           "message": "wording-only edit of %s since %s: \"%s\" now reads \"%s\"" % (
                               label, ref, before["text"], stmt["text"])})
        for key in ("status", "applies", "evidence", "critical"):
            if before[key] != stmt[key]:
                def show(v):
                    return ", ".join(v) if isinstance(v, list) else str(v).lower()
                report.append({"kind": "fields", "id": sid, "field": key,
                               "message": "%s of %s changed from %s to %s since %s" % (
                                   key, label, show(before[key]), show(stmt[key]), ref)})
    return report


# Report kinds that a newly pinned repository has by the dozen. The text output
# gives one line for each of them unless --all asks for every item.
GROUPED = {
    "no-impl": ("accepted statements in scope with no impl marker", "id"),
    "synonym": ("refused synonyms in use", "synonym"),
}
GROUP_ABOVE = 3


def grouped(report: List[dict]) -> List[dict]:
    """The report with each long run of a grouped kind folded into one line."""
    counts = {}
    for item in report:
        counts[item["kind"]] = counts.get(item["kind"], 0) + 1
    out: List[dict] = []
    done = set()
    for item in report:
        kind = item["kind"]
        if kind not in GROUPED or counts[kind] <= GROUP_ABOVE:
            out.append(item)
            continue
        if kind in done:
            continue
        done.add(kind)
        label, key = GROUPED[kind]
        same = [other for other in report if other["kind"] == kind]
        if kind == "synonym":
            same.sort(key=lambda other: (-other["count"], other[key]))
            names = ["%s %d" % (other[key], other["count"]) for other in same[:GROUP_ABOVE]]
        else:
            names = [other[key] for other in same[:GROUP_ABOVE]]
        out.append({"message": "%d %s: %s, and %d more; list them with check --all" % (
            len(same), label, ", ".join(names), len(same) - GROUP_ABOVE)})
    return out


def emit(problems: List[Problem], report: List[dict], as_json: bool, mode: str, out, summary=None,
         every: bool = False) -> int:
    problems = sorted(problems, key=Problem.sort_key)
    code = exit_code(problems)
    if as_json:
        data = {
            "ok": code == 0,
            "exit": code,
            "mode": mode,
            "errors": [p.as_json() for p in problems],
            "report": report,
        }
        if summary is not None:
            data["summary"] = summary
        out.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
        return code
    for p in problems:
        out.write(p.text() + "\n")
    if report:
        out.write("report:\n")
        for item in (report if every else grouped(report)):
            where = ""
            if "file" in item:
                where = "%s:%d  " % (item["file"], item["line"])
            out.write("  %s%s\n" % (where, item["message"]))
    if summary is not None:
        out.write("summary:\n")
        out.write("  pinned spec %s (sha256 %s)\n" % (summary["pinned"]["commit"][:12], summary["pinned"]["sha256"][:12]))
        out.write("  scanned %d file%s\n" % (summary["files"], "" if summary["files"] == 1 else "s"))
        for name, n in sorted(summary["names"].items()):
            ledger = "no ledger entry" if n["ledger"] is None else "ledger %d" % n["ledger"]
            excepted = ", %d excepted" % n["excepted"] if n["excepted"] else ""
            out.write("  %s: %d, %s%s\n" % (name, n["count"], ledger, excepted))
    if problems:
        out.write("failed: %d error%s\n" % (len(problems), "" if len(problems) == 1 else "s"))
    else:
        out.write("passed\n")
    return code


def cmd_build(args, cwd, out) -> int:
    root, _ = need("spec", cwd)
    index, problems, _ = spec_problems(root, editorial=args.editorial)
    if problems:
        return emit(problems, [], False, "spec", out)
    text = render(index)
    path = os.path.join(root, "index.json")
    if args.check:
        committed = None
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                committed = f.read()
        if committed != text:
            return emit([Problem("index.json", 1, "index.json differs from a fresh build",
                                 "run vapor-spec build and commit index.json")], [], False, "spec", out)
        out.write("index.json is current: %d terms, %d statements\n" % (len(index["terms"]), len(index["statements"])))
        return 0
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    out.write("wrote index.json: %d terms, %d statements\n" % (len(index["terms"]), len(index["statements"])))
    return 0


def cmd_check(args, cwd, out) -> int:
    root, kind = need("", cwd)
    if kind == "spec":
        index, problems, report = spec_problems(root, baseline_ref=args.diff_base)
        fresh = render(index)
        path = os.path.join(root, "index.json")
        if not os.path.isfile(path):
            problems.append(Problem("index.json", 1, "index.json is missing", "run vapor-spec build and commit index.json"))
        else:
            with open(path, "r", encoding="utf-8") as f:
                if f.read() != fresh:
                    problems.append(Problem("index.json", 1, "index.json differs from a fresh build",
                                            "run vapor-spec build (with --editorial for a wording-only change) and commit index.json"))
        return emit(problems, report, args.json, "spec", out, every=args.all)
    problems, report, summary = check_product(root, diff_base=args.diff_base)
    return emit(problems, report, args.json, "product", out, summary=summary, every=args.all)


def cmd_terms(args, cwd, out) -> int:
    root, kind = need("", cwd)
    index = current_index(root, kind)
    for name, term in sorted(index["terms"].items(), key=lambda kv: kv[0].lower()):
        parts = ["%s (%s)" % (name, term["status"])]
        if term["was"]:
            parts.append("was: %s" % ", ".join(term["was"]))
        if term["never"]:
            parts.append("never: %s" % ", ".join(term["never"]))
        out.write("  ".join(parts) + "\n")
    return 0


def _show_term(name, term, out):
    out.write("term[%s]  %s since %s, source %s\n" % (name, term["status"], term["since"], term["source"]))
    out.write(term["text"] + "\n")
    if term["was"]:
        out.write("was: %s\n" % ", ".join(term["was"]))
    if term["kept"]:
        out.write("kept: %s\n" % term["kept"])
    if term["never"]:
        out.write("never: %s\n" % ", ".join(term["never"]))
    for note in term["note"]:
        out.write("note: %s\n" % note)


def _show_statement(sid, stmt, out):
    suffix = "" if stmt["version"] == 1 else "+%d" % stmt["version"]
    out.write("spec[%s%s]  %s, source %s\n" % (sid, suffix, stmt["status"], stmt["source"]))
    out.write(stmt["text"] + "\n")
    out.write("applies: %s\n" % ", ".join(stmt["applies"]))
    out.write("evidence: %s\n" % ", ".join(stmt["evidence"]))
    if stmt["critical"]:
        out.write("critical: yes\n")
    if stmt["was"]:
        out.write("was: %s\n" % ", ".join(stmt["was"]))
    if stmt["replaced-by"]:
        out.write("replaced by: %s\n" % stmt["replaced-by"])
    for note in stmt["note"]:
        out.write("note: %s\n" % note)
    out.write("defined at %s:%d\n" % (stmt["file"], stmt["line"]))


def cmd_platforms(args, cwd, out) -> int:
    root, _ = need("spec", cwd)
    data = platforms.read(root)
    for value, key in ((args.feature, "features"), (args.platform, "platforms")):
        if value and value not in data[key]:
            raise usage("unknown " + key + ": " + value, "select an id in platforms.json")
    if args.check:
        out.write("Checked %d features, %d platforms and %d evidence records.\n" %
                  (len(data["features"]), len(data["platforms"]), len(data["evidence"])))
    else:
        out.write(platforms.table(data, args.feature, args.platform))
    return 0


def cmd_show(args, cwd, out) -> int:
    root, kind = need("", cwd)
    index = current_index(root, kind)
    query = args.what.strip()
    sid = query.partition("+")[0]
    if sid in index["statements"]:
        _show_statement(sid, index["statements"][sid], out)
        return 0
    new = renamed_to(index, sid)
    if new:
        out.write("%s was renamed to %s\n" % (sid, new))
        _show_statement(new, index["statements"][new], out)
        return 0
    for name, term in index["terms"].items():
        if name.lower() == query.lower():
            _show_term(name, term, out)
            return 0
    for name, term in index["terms"].items():
        if query.lower() in term["was"]:
            out.write("\"%s\" is a retired name; the term is %s\n" % (query, name))
            _show_term(name, term, out)
            return 0
    raise usage("no term or statement named \"%s\"" % query, "list terms with vapor-spec terms, or search with vapor-spec find")


def cmd_find(args, cwd, out) -> int:
    root, kind = need("", cwd)
    index = current_index(root, kind)
    wanted = [w.lower() for w in args.words]
    hits = 0
    for name, term in sorted(index["terms"].items(), key=lambda kv: kv[0].lower()):
        hay = " ".join([name, term["text"], term["kept"] or ""] + term["was"] + term["never"] + term["note"]).lower()
        if all(w in hay for w in wanted):
            out.write("term[%s]  %s\n" % (name, term["text"]))
            hits += 1
    for sid, stmt in sorted(index["statements"].items()):
        hay = " ".join([sid, stmt["text"]] + stmt["note"] + stmt["was"]).lower()
        if all(w in hay for w in wanted):
            out.write("spec[%s]  %s\n" % (sid, stmt["text"]))
            hits += 1
    if not hits:
        out.write("no matches\n")
    return 0


def cmd_status(args, cwd, out) -> int:
    root, kind = need("", cwd)
    if args.proposed:
        index = current_index(root, kind)
        rows = []
        for name, term in sorted(index["terms"].items(), key=lambda kv: kv[0].lower()):
            if term["status"] == "proposed":
                rows.append({"kind": "term", "id": name, "source": term["source"], "text": term["text"]})
        for sid, stmt in sorted(index["statements"].items()):
            if stmt["status"] == "proposed":
                rows.append({"kind": "statement", "id": sid, "source": stmt["source"], "text": stmt["text"]})
        if args.json:
            out.write(json.dumps({"proposed": rows}, indent=2, sort_keys=True) + "\n")
        else:
            for r in rows:
                label = "term[%s]" % r["id"] if r["kind"] == "term" else "spec[%s]" % r["id"]
                out.write("%s  %s\n" % (label, r["text"]))
            if not rows:
                out.write("nothing awaits the owner\n")
        return 0
    rows = []
    if kind == "spec":
        index = current_index(root, kind)
        for sid, stmt in sorted(index["statements"].items()):
            rows.append({"id": sid, "version": stmt["version"], "status": stmt["status"], "applies": stmt["applies"]})
        if args.json:
            out.write(json.dumps({"statements": rows}, indent=2, sort_keys=True) + "\n")
        else:
            for r in rows:
                out.write("%s  %s  applies: %s\n" % (r["id"], r["status"], ", ".join(r["applies"])))
        return 0
    require_lock(root)
    state, problems = load_product(root)
    for sid, stmt in sorted(state.index["statements"].items()):
        local = [c for c in stmt["applies"] if c in state.cfg.components]
        if not local:
            continue
        derived = state.state(sid)
        rows.append({"id": sid, "version": stmt["version"], "status": stmt["status"],
                     "components": {c: derived for c in local},
                     "verify": ["%s:%d" % p for p in state.verify.get(sid, [])]})
    if args.json:
        out.write(json.dumps({"statements": rows}, indent=2, sort_keys=True) + "\n")
    else:
        for r in rows:
            where = "  verify at %s" % ", ".join(r["verify"]) if r["verify"] else ""
            out.write("%s  %s  %s%s\n" % (r["id"], r["status"],
                                          "  ".join("%s: %s" % kv for kv in sorted(r["components"].items())), where))
        if not rows:
            out.write("no statements apply to %s\n" % ", ".join(state.cfg.components))
    return 0


def cmd_sync(args, cwd, out) -> int:
    root = os.path.abspath(cwd)
    if is_spec_repository(root):
        raise usage("sync runs in a product repository, not the spec repository", "change to the product repository")
    digest = sync(root, os.path.abspath(os.path.join(cwd, args.index)), args.commit, label=args.index)
    out.write("pinned spec %s in .spec/index.json (sha256 %s)\n" % (args.commit, digest[:12]))
    return 0


def cmd_uses(args, cwd, out) -> int:
    """List where the counted uses of retired names are, so a rename or an exception can be planned."""
    root, _ = need("product", cwd)
    state, _problems = load_product(root)
    wanted = args.name.lower() if args.name else None
    by_name: dict = {}
    for use in state.scan.occurrences:
        if wanted is None or use.name.lower() == wanted:
            by_name.setdefault(use.name, []).append(use)
    known = sorted(rule.name for rule in name_rules(state.index))
    if wanted is not None and wanted not in (n.lower() for n in known):
        raise usage("%s is not a retired name in the pinned spec" % args.name,
                    "choose one of: %s" % ", ".join(known))
    for name in sorted(by_name):
        uses = by_name[name]
        excepted = state.scan.excepted.get(name, 0)
        out.write("%s: %d%s\n" % (name, len(uses), ", %d more excepted" % excepted if excepted else ""))
        if args.lines:
            for use in sorted(uses, key=lambda u: (u.path, u.line, u.identifier)):
                out.write("  %s:%d  %s\n" % (use.path, use.line, use.identifier))
            continue
        files: dict = {}
        for use in uses:
            files[use.path] = files.get(use.path, 0) + 1
        for path, count in sorted(files.items(), key=lambda item: (-item[1], item[0])):
            out.write("  %5d  %s\n" % (count, path))
    if not by_name:
        out.write("no counted uses\n")
    return 0


def cmd_ledger(args, cwd, out) -> int:
    root, _ = need("product", cwd)
    changes = ledger_command(root, init=args.init)
    for line in changes:
        out.write(line + "\n")
    out.write("wrote .spec/ledger.json\n" if changes else ".spec/ledger.json unchanged\n")
    return 0


def cmd_rollup(args, cwd, out) -> int:
    from .rollup import compute_rollup, format_rollup_text

    root, kind = find_root(cwd)
    inferred_spec = root if kind == "spec" else None
    payload = compute_rollup(
        repo_args=args.repos,
        cwd=cwd,
        spec_root=args.spec_root,
        inferred_spec_root=inferred_spec,
        critical_only=args.critical,
        accepted_only=args.accepted,
        component_filter=args.component,
        require_verified=args.require_verified,
    )
    if args.json:
        out.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        out.write(format_rollup_text(payload, critical_only=args.critical, require_verified=args.require_verified))
    return 0 if payload["ok"] else 1


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("vapor-spec: %s\n" % message)
        raise SystemExit(2)


def parser() -> argparse.ArgumentParser:
    p = _Parser(prog="vapor-spec", description="Check the Vapor spec and the repositories that implement it.")
    p.add_argument("--version", action="version", version="vapor-spec %s" % __version__)
    sub = p.add_subparsers(dest="command", metavar="COMMAND", parser_class=_Parser)
    s = sub.add_parser("build", help="parse every entry and write index.json")
    s.add_argument("--check", action="store_true", help="fail when the committed index.json differs from a fresh build")
    s.add_argument("--editorial", action="store_true", help="record text edits at the same version as wording-only changes")
    s.set_defaults(func=cmd_build)
    s = sub.add_parser("check", help="run every rule for this repository")
    s.add_argument("--diff-base", metavar="REF", help="compare with REF: list added lines that raise a count")
    s.add_argument("--json", action="store_true", help="print a JSON result for machines")
    s.add_argument("--all", action="store_true", help="list every report item instead of one line for each long group")
    s.set_defaults(func=cmd_check)
    s = sub.add_parser("terms", help="list terms with their retired names")
    s.set_defaults(func=cmd_terms)
    s = sub.add_parser("show", help="print one term or statement")
    s.add_argument("what", metavar="ID_OR_TERM")
    s.set_defaults(func=cmd_show)
    s = sub.add_parser("find", help="search terms and statements")
    s.add_argument("words", metavar="WORDS", nargs="+")
    s.set_defaults(func=cmd_find)
    s = sub.add_parser("status", help="list statements with their derived state")
    s.add_argument("--proposed", action="store_true", help="list what awaits the owner")
    s.add_argument("--json", action="store_true", help="print JSON")
    s.set_defaults(func=cmd_status)
    s = sub.add_parser("sync", help="pin a built index into .spec/ and write the lock")
    s.add_argument("index", metavar="INDEX_JSON")
    s.add_argument("--commit", required=True, metavar="SHA")
    s.set_defaults(func=cmd_sync)
    s = sub.add_parser("platforms", help="show feature availability and its evidence")
    mode = s.add_mutually_exclusive_group()
    mode.add_argument("--table", action="store_true", help="print the Markdown table (default)")
    mode.add_argument("--check", action="store_true", help="verify evidence types, features and platforms")
    s.add_argument("--feature", help="show one feature")
    s.add_argument("--platform", help="show one platform")
    s.set_defaults(func=cmd_platforms)
    s = sub.add_parser("uses", help="list the files that hold counted uses of retired names")
    s.add_argument("name", metavar="NAME", nargs="?", help="one retired name; every retired name when left out")
    s.add_argument("--lines", action="store_true", help="list each use with its line and identifier")
    s.set_defaults(func=cmd_uses)

    s = sub.add_parser("ledger", help="write the first ledger, or lower stored counts")
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--init", action="store_true", help="write the ledger, or add names it lacks")
    g.add_argument("--tighten", action="store_true", help="lower stored counts to the current ones")
    s.set_defaults(func=cmd_ledger)

    s = sub.add_parser("rollup", help="aggregate statement coverage and verification across product repositories")
    s.add_argument("--spec-root", metavar="DIR", help="path to the vapor-spec repository")
    s.add_argument("--critical", action="store_true", help="include only statements marked critical: yes")
    s.add_argument("--accepted", action="store_true", help="include only accepted statements")
    s.add_argument("--component", metavar="COMP", help="include only statements applying to COMP")
    s.add_argument("--require-verified", action="store_true",
                   help="exit 1 when any selected statement is not verified in its declared components")
    s.add_argument("--json", action="store_true", help="print deterministic JSON")
    s.add_argument("repos", metavar="REPO", nargs="+", help="product repository checkouts with .spec/")
    s.set_defaults(func=cmd_rollup)
    return p


def main(argv: Optional[List[str]] = None, cwd: Optional[str] = None, out=None) -> int:
    out = out or sys.stdout
    cwd = cwd or os.getcwd()
    args = parser().parse_args(argv)
    if not getattr(args, "command", None):
        parser().print_help(out)
        return 2
    as_json = getattr(args, "json", False)
    try:
        return args.func(args, cwd, out)
    except Fatal as err:
        return emit(err.problems, [], as_json, "error", out)
    except BrokenPipeError:
        return 0
    except Exception as err:  # Exit 1 means a gate failed; a crash must never look like one.
        traceback.print_exc(file=sys.stderr)
        problem = Problem("<internal>", 1, "internal error: %s: %s" % (type(err).__name__, err),
                          "report this with the command line and the input files", malformed=True)
        return emit([problem], [], as_json, "error", out)
