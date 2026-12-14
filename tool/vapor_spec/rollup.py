# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Aggregate statement coverage, verification state, and pin alignment across product repositories."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
from typing import Dict, List, Optional, Set, Tuple

from .check import (
    INDEX,
    is_product_repository,
    load_ledger,
    load_product,
    require_lock,
)
from .index import build_index, is_spec_repository, load_index_file, load_spec, render
from .problems import Fatal, Problem

META_COMPONENTS = frozenset(("guides", "spec"))
STATE_RANK = {"missing": 0, "implemented": 1, "verified": 2}


def _usage(message: str, fix: str) -> Fatal:
    return Fatal(Problem("<command line>", 1, message, fix, malformed=True))


def _prefix_fatal(err: Fatal, label: str) -> Fatal:
    return Fatal([
        Problem(
            "%s/%s" % (label, p.file) if not p.file.startswith("<") else p.file,
            p.line,
            p.message,
            p.fix,
            p.detail,
            p.gate,
            malformed=True,
        )
        for p in err.problems
    ])


def _spec_from_root(spec_root: str) -> Tuple[dict, Optional[str], str]:
    spec = load_spec(spec_root)
    malformed = [p for p in spec.problems if p.malformed]
    if malformed:
        raise Fatal(malformed)
    on_disk = None
    disk_path = os.path.join(spec_root, "index.json")
    if os.path.isfile(disk_path):
        _, on_disk = load_index_file(disk_path, "index.json")
    index, problems = build_index(spec, baseline=on_disk, recorded=on_disk)
    if problems:
        raise Fatal(problems)
    raw = render(index).encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    commit = _matching_git_head(spec_root, digest)
    return index, commit, digest


def _matching_git_head(spec_root: str, expected_sha256: str) -> Optional[str]:
    try:
        head = subprocess.run(
            ["git", "-C", spec_root, "rev-parse", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if head.returncode != 0:
            return None
        sha = head.stdout.decode("utf-8", "replace").strip()
        blob = subprocess.run(
            ["git", "-C", spec_root, "show", "HEAD:index.json"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if blob.returncode != 0:
            return None
        if hashlib.sha256(blob.stdout).hexdigest() == expected_sha256:
            return sha
    except OSError:
        return None
    return None


def _repo_labels(paths: List[str], cwd: str) -> List[str]:
    basenames = [os.path.basename(p.rstrip(os.sep)) or p for p in paths]
    counts: Dict[str, int] = {}
    for name in basenames:
        counts[name] = counts.get(name, 0) + 1
    labels = []
    for path, name in zip(paths, basenames):
        if counts[name] > 1:
            labels.append(os.path.relpath(path, cwd))
        else:
            labels.append(name)
    return labels


def compute_rollup(
    repo_args: List[str],
    cwd: str,
    spec_root: Optional[str] = None,
    inferred_spec_root: Optional[str] = None,
    critical_only: bool = False,
    accepted_only: bool = False,
    component_filter: Optional[str] = None,
    require_verified: bool = False,
) -> dict:
    if not repo_args:
        raise _usage("rollup needs at least one product repository", "pass one or more product repository directories")

    resolved_roots: List[str] = []
    seen_real: Set[str] = set()
    for arg in repo_args:
        full = os.path.abspath(os.path.join(cwd, arg))
        real = os.path.realpath(full)
        if real in seen_real:
            raise _usage("repository \"%s\" is listed more than once" % arg, "list each product repository once")
        seen_real.add(real)
        if not os.path.isdir(full) or not is_product_repository(full):
            raise Fatal(Problem(arg, 1, "\"%s\" has no .spec directory" % arg,
                                "pass a product repository after vapor-spec sync", malformed=True))
        resolved_roots.append(full)

    labels = _repo_labels(resolved_roots, cwd)

    index: Optional[dict] = None
    spec_commit: Optional[str] = None
    spec_sha256: Optional[str] = None
    if spec_root is not None:
        abs_spec = os.path.abspath(os.path.join(cwd, spec_root))
        if not is_spec_repository(abs_spec):
            raise _usage("\"%s\" is not a vapor-spec repository" % spec_root,
                         "pass a directory containing glossary.md and components.json")
        index, spec_commit, spec_sha256 = _spec_from_root(abs_spec)
    elif inferred_spec_root is not None:
        index, spec_commit, spec_sha256 = _spec_from_root(inferred_spec_root)

    loaded_repos = []
    for arg, root, label in zip(repo_args, resolved_roots, labels):
        rel_display = os.path.normpath(arg)
        try:
            lock = require_lock(root)
            state, repo_problems = load_product(root, untracked=False)
            _, _, ledger_problems = load_ledger(root, state.index)
        except Fatal as err:
            raise _prefix_fatal(err, rel_display)
        config_problems = repo_problems + ledger_problems
        if config_problems:
            raise _prefix_fatal(Fatal(config_problems), rel_display)
        loaded_repos.append((rel_display, root, label, lock, state))

    if index is None:
        _, first_root, _, first_lock, _ = loaded_repos[0]
        _, index = load_index_file(os.path.join(first_root, INDEX), INDEX)
        spec_commit = first_lock["commit"]
        spec_sha256 = first_lock["sha256"]

    assert index is not None and spec_sha256 is not None

    if component_filter is not None and component_filter not in index["components"]:
        raise _usage(
            "unknown component \"%s\"" % component_filter,
            "choose one of: %s" % ", ".join(sorted(index["components"])),
        )

    target_statements = index["statements"]
    distinct_commits = sorted({item[3]["commit"] for item in loaded_repos})
    distinct_digests = sorted({item[3]["sha256"] for item in loaded_repos})

    repositories_out = []
    declared_components: Set[str] = set()
    # Map component -> list of (label, impl_map, verify_map, pointer_failures)
    by_component: Dict[str, List[Tuple[str, Dict[str, List[tuple]], Dict[str, List[tuple]], Dict[str, List[str]]]]] = {}

    for rel_display, _root, label, lock, state in loaded_repos:
        drift: List[str] = []
        if spec_commit is not None and lock["commit"] != spec_commit:
            drift.append("pins commit %s while target spec is %s" % (lock["commit"][:12], spec_commit[:12]))
        elif lock["sha256"] != spec_sha256:
            drift.append("pins index sha256 %s while target spec is %s" % (lock["sha256"][:12], spec_sha256[:12]))
        elif len(distinct_commits) > 1:
            drift.append("pins commit %s while peer repositories pin %s" % (
                lock["commit"][:12], ", ".join(c[:12] for c in distinct_commits if c != lock["commit"])))

        impl_map: Dict[str, List[tuple]] = {}
        verify_map: Dict[str, List[tuple]] = {}
        for marker in state.scan.markers:
            ident, plus, ver = marker.inner.partition("+")
            version = int(ver) if plus and ver.isdigit() else 1 if not plus else None
            if ident in target_statements and version == target_statements[ident]["version"]:
                if marker.verb == "impl":
                    impl_map.setdefault(ident, []).append((marker.path, marker.line))
                elif marker.verb == "verify":
                    verify_map.setdefault(ident, []).append((marker.path, marker.line))

        for comp in state.cfg.components:
            if comp in index["components"]:
                declared_components.add(comp)
                by_component.setdefault(comp, []).append((label, impl_map, verify_map, state.pointer_failures))

        repositories_out.append({
            "commit": lock["commit"],
            "components": list(state.cfg.components),
            "date": lock["date"],
            "name": label,
            "path": rel_display,
            "pin_drift": drift,
            "sha256": lock["sha256"],
        })

    pins_aligned = (
        len(distinct_commits) == 1
        and len(distinct_digests) == 1
        and all(not r["pin_drift"] for r in repositories_out)
    )

    component_order = sorted(index["components"])
    comp_order_set = set(component_order)
    comp_stats: Dict[str, dict] = {}
    for comp in component_order:
        if component_filter is not None and comp != component_filter:
            continue
        if component_filter is None and comp in META_COMPONENTS:
            continue
        holders = [entry[0] for entry in by_component.get(comp, [])]
        comp_stats[comp] = {
            "declared": comp in declared_components,
            "implemented": 0,
            "missing": 0,
            "repositories": holders,
            "total": 0,
            "unpinned": 0,
            "verified": 0,
        }

    statements_out = []
    unverified_critical: List[str] = []
    total_verified = 0
    total_implemented = 0
    total_missing = 0
    declared_unverified = 0

    for sid, stmt in sorted(target_statements.items()):
        if stmt["status"] == "retired":
            continue
        if critical_only and not stmt["critical"]:
            continue
        if accepted_only and stmt["status"] != "accepted":
            continue
        if component_filter is not None:
            if component_filter not in stmt["applies"]:
                continue
            applicable = [component_filter]
        else:
            applicable = [c for c in stmt["applies"] if c not in META_COMPONENTS and c in comp_order_set]
            if not applicable:
                continue

        per_comp: Dict[str, str] = {}
        verify_locs: List[str] = []
        seen_locs: Set[str] = set()

        for comp in applicable:
            holders = by_component.get(comp, [])
            if not holders:
                per_comp[comp] = "unpinned"
                comp_stats[comp]["total"] += 1
                comp_stats[comp]["unpinned"] += 1
                continue
            best = "missing"
            for repo_label, impl_map, verify_map, pointer_failures in holders:
                is_verified = bool(verify_map.get(sid)) and not pointer_failures.get(sid)
                if is_verified:
                    candidate = "verified"
                    for path, line in verify_map.get(sid, []):
                        loc = "%s:%s:%d" % (repo_label, path, line)
                        if loc not in seen_locs:
                            seen_locs.add(loc)
                            verify_locs.append(loc)
                elif impl_map.get(sid):
                    candidate = "implemented"
                else:
                    candidate = "missing"
                if STATE_RANK[candidate] > STATE_RANK[best]:
                    best = candidate
            per_comp[comp] = best
            comp_stats[comp]["total"] += 1
            comp_stats[comp][best] += 1

        states = list(per_comp.values())
        if all(s == "verified" for s in states):
            overall = "verified"
            total_verified += 1
        elif any(s in ("verified", "implemented") for s in states):
            overall = "implemented"
            total_implemented += 1
        else:
            overall = "missing"
            total_missing += 1

        declared_app = [c for c in applicable if c in declared_components]
        is_declared_verified = all(per_comp[c] == "verified" for c in declared_app)
        if declared_app and not is_declared_verified:
            declared_unverified += 1

        if stmt["critical"] and overall != "verified":
            unverified_critical.append(sid)

        statements_out.append({
            "components": per_comp,
            "critical": stmt["critical"],
            "declared_verified": is_declared_verified,
            "id": sid,
            "state": overall,
            "status": stmt["status"],
            "verify": verify_locs,
            "version": stmt["version"],
        })

    gate_ok = not require_verified or declared_unverified == 0

    # Keep only components that apply to at least one selected statement or were explicitly requested or declared.
    filtered_components = {
        comp: stats
        for comp, stats in comp_stats.items()
        if stats["total"] > 0 or comp in declared_components or comp == component_filter
    }

    return {
        "components": filtered_components,
        "filters": {
            "accepted": accepted_only,
            "component": component_filter,
            "critical": critical_only,
        },
        "ok": gate_ok,
        "pin_alignment": {
            "aligned": pins_aligned,
            "commits": distinct_commits,
            "spec_commit": spec_commit,
            "spec_sha256": spec_sha256,
        },
        "repositories": repositories_out,
        "statements": statements_out,
        "totals": {
            "declared_unverified": declared_unverified,
            "implemented": total_implemented,
            "missing": total_missing,
            "total": len(statements_out),
            "unverified_critical": len(unverified_critical),
            "verified": total_verified,
        },
        "unverified_critical": unverified_critical,
    }


def format_rollup_text(data: dict, critical_only: bool = False, require_verified: bool = False) -> str:
    lines: List[str] = []
    pin = data["pin_alignment"]
    repos = data["repositories"]
    repo_word = "repository" if len(repos) == 1 else "repositories"
    if pin["aligned"]:
        commit_label = pin["commits"][0][:12] if pin["commits"] else (pin["spec_sha256"] or "")[:12]
        lines.append("pins: aligned at %s (%d %s)" % (commit_label, len(repos), repo_word))
    else:
        lines.append("pins: drift across %d %s" % (len(repos), repo_word))
        for repo in repos:
            for reason in repo["pin_drift"]:
                lines.append("  %s: %s" % (repo["name"], reason))

    totals = data["totals"]
    lines.append(
        "statements: %d total, %d verified, %d implemented, %d missing (%d unverified critical)"
        % (
            totals["total"],
            totals["verified"],
            totals["implemented"],
            totals["missing"],
            totals["unverified_critical"],
        )
    )

    if data["components"]:
        lines.append("components:")
        width = max(len(c) for c in data["components"])
        for comp, stats in sorted(data["components"].items()):
            if stats["declared"]:
                holders = ", ".join(stats["repositories"])
                lines.append(
                    "  %-*s  %d/%d verified, %d implemented, %d missing  (%s)"
                    % (width, comp, stats["verified"], stats["total"], stats["implemented"], stats["missing"], holders)
                )
            else:
                lines.append("  %-*s  0/%d verified, %d unpinned" % (width, comp, stats["total"], stats["unpinned"]))

    stmt_by_id = {s["id"]: s for s in data["statements"]}
    if critical_only:
        unverified = [s for s in data["statements"] if s["state"] != "verified"]
        heading = "unverified statements"
    else:
        unverified = [stmt_by_id[sid] for sid in data["unverified_critical"]]
        heading = "unverified critical"

    if unverified:
        lines.append("%s (%d):" % (heading, len(unverified)))
        for s in unverified:
            suffix = "" if s["version"] == 1 else "+%d" % s["version"]
            comp_summary = ", ".join("%s: %s" % kv for kv in sorted(s["components"].items()))
            lines.append("  %s%s  %s" % (s["id"], suffix, comp_summary))

    if require_verified:
        bad = totals["declared_unverified"]
        if bad:
            lines.append("failed: %d %s unverified in declared components" % (
                bad, "statement is" if bad == 1 else "statements are"))
        else:
            lines.append("passed")
    return "\n".join(lines) + "\n"
