"""Offline release-guide rehearsal using a pinned package and synthetic host facts.

Run from the repository root with python3 -B -m fixtures.workflows.rehearsal.
The output models a proposal. This fixture never contacts a host or delivers a passage.
"""

import hashlib
import json
from pathlib import Path

from . import preview

ROOT = Path(__file__).resolve().parent


def load_case():
    return json.loads((ROOT / "rehearsal-case.json").read_text())


def compact(exercise, limit):
    """Preserve every marked failure and its line in this structured source."""
    if limit < 1 or not exercise:
        raise ValueError("invalid exercise or line budget")
    if any(item["kind"] not in {"context", "failed_check"} for item in exercise):
        raise ValueError("unrecognized evidence kind")
    source_bytes = json.dumps(exercise, sort_keys=True, separators=(",", ":")).encode()
    failures = {i for i, item in enumerate(exercise) if item["kind"] == "failed_check"}
    if len(failures) > limit:
        raise ValueError("failure evidence exceeds the line budget")
    context = [i for i in range(len(exercise)) if i not in failures]
    kept = sorted(failures.union(context[:limit - len(failures)]))
    return {
        "source": "source.guide.exercise", "revision": hashlib.sha256(source_bytes).hexdigest(),
        "omitted_lines": len(exercise) - len(kept),
        "lines": [{"line": i + 1, **exercise[i]} for i in kept],
    }


def rehearse(case, host, line_limit=3):
    graph = preview.load(ROOT / case["package"], case["revision"])
    step = next(s for s in graph["steps"] if s["id"] == case["step"])
    result = {"mode": "synthetic_preview", "package": graph["package"],
              "revision": graph["revision"], "step": step["id"]}
    grants = [graph["grants"][g] for g in step["grants"]]
    requires = {(g["subject"], g["recipient"]) for g in grants if g["kind"] == "disclose"}
    if (host["role"] != step["role"] or host["recipient"] != case["bound_recipient"]
            or any((ref, host["role"]) not in requires or ref not in host["allowed_sources"]
                   for ref in step["inputs"])):
        return {**result, "status": "blocked", "reason": "recipient_or_source"}
    profile = case["profile"]
    routes = [{"model": model, "available": model in host["available"]}
              for model in profile["candidates"]]
    picked = next((r["model"] for r in routes if r["available"]), None)
    if picked is None:
        return {**result, "status": "blocked", "reason": "no_eligible_candidate"}
    if host["available_fuel"] < host["estimate_fuel"]:
        return {**result, "status": "blocked", "reason": "insufficient_fuel"}
    try:
        passage = compact(case["exercise"], line_limit)
    except ValueError:
        return {**result, "status": "blocked", "reason": "cannot_preserve_evidence"}
    return {
        **result, "status": "preview", "recipient": host["recipient"],
        "profile": profile["name"], "profile_revision": profile["revision"],
        "candidates": routes, "proposed_model": picked, "observed_model": None,
        "fuel": {"would_reserve": host["estimate_fuel"], "measured": None, "cash_charge": None},
        "inputs": {"source.release.id": case["release"], "source.guide.exercise": passage},
    }


if __name__ == "__main__":
    public_case = load_case()
    print(json.dumps(rehearse(public_case, public_case["host"]), indent=2))
