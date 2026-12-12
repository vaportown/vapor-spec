"""Offline release-guide rehearsal using a pinned package and synthetic host facts.

Run from the repository root with python3 -B -m fixtures.workflows.rehearsal.
The output models a proposal. This fixture never contacts a host or delivers a passage.
"""

import hashlib
import json
from pathlib import Path

from . import preview

ROOT = Path(__file__).resolve().parent
CHECK_INPUTS = {"source.release.id", "source.guide.exercise"}


def load_case():
    return json.loads((ROOT / "rehearsal-case.json").read_text())


def compact(exercise, limit):
    """Preserve every marked failure and its line in this structured source."""
    if type(limit) is not int or limit < 1 or type(exercise) is not list or not exercise:
        raise ValueError("invalid exercise or line budget")
    for i, item in enumerate(exercise):
        preview.fields(item, "kind text", f"rehearsal-case.json#/exercise/{i}")
        if item["kind"] not in ("context", "failed_check") or type(item["text"]) is not str:
            raise ValueError("invalid exercise evidence")
    source_bytes = json.dumps(exercise, sort_keys=True, separators=(",", ":")).encode()
    failures = {i for i, item in enumerate(exercise) if item["kind"] == "failed_check"}
    if len(failures) > limit:
        raise ValueError("failure evidence exceeds the line budget")
    context = [i for i in range(len(exercise)) if i not in failures]
    kept = sorted(failures.union(context[:limit - len(failures)]))
    return {
        "source": "source.guide.exercise", "revision": hashlib.sha256(source_bytes).hexdigest(),
        "omitted_lines": len(exercise) - len(kept),
        "lines": [{"line": i + 1, "kind": exercise[i]["kind"], "text": exercise[i]["text"]}
                  for i in kept],
    }


def rehearse(case, host, line_limit=3):
    preview.check(case.get("package") == "release-guide", "rehearsal-case.json#/package")
    preview.check(case.get("step") == "check", "rehearsal-case.json#/step")
    graph = preview.load(ROOT / "release-guide", case["revision"])
    preview.check(graph["package"] == "vapor-examples/release-guide", "manifest.json#/id")
    step = next((s for s in graph["steps"] if s["id"] == "check"), None)
    preview.check(step is not None and step["primitive"] == "mission.pass" and step["role"] == "checker"
                  and set(step["inputs"]) == CHECK_INPUTS, "rehearsal-case.json#/step")
    result = {"mode": "synthetic_preview", "package": graph["package"],
              "revision": graph["revision"], "step": step["id"]}
    grants = [graph["grants"][g] for g in step["grants"]]
    requires = {(g["subject"], g["recipient"]) for g in grants if g["kind"] == "disclose"}
    if (host["role"] != step["role"] or host["recipient"] != case["bound_recipient"]
            or type(host.get("allowed_sources")) is not list
            or any((ref, host["role"]) not in requires or ref not in host["allowed_sources"]
                   for ref in step["inputs"])):
        return {**result, "status": "blocked", "reason": "recipient_or_source"}
    profile = case["profile"]
    routes = [{"model": model, "available": model in host["available"]}
              for model in profile["candidates"]]
    picked = next((r["model"] for r in routes if r["available"]), None)
    if picked is None:
        return {**result, "status": "blocked", "reason": "no_eligible_candidate"}
    available, estimate = host.get("available_fuel"), host.get("estimate_fuel")
    if any(type(count) is not int or count < 0 for count in (available, estimate)):
        return {**result, "status": "blocked", "reason": "invalid_fuel"}
    if available < estimate:
        return {**result, "status": "blocked", "reason": "insufficient_fuel"}
    try:
        passage = compact(case["exercise"], line_limit)
    except ValueError:
        return {**result, "status": "blocked", "reason": "cannot_preserve_evidence"}
    return {
        **result, "status": "preview", "recipient": host["recipient"],
        "profile": profile["name"], "profile_revision": profile["revision"],
        "candidates": routes, "proposed_model": picked, "observed_model": None,
        "fuel": {"would_reserve": estimate, "measured": None, "cash_charge": None},
        "inputs": {"source.release.id": case["release"], "source.guide.exercise": passage},
    }


if __name__ == "__main__":
    public_case = load_case()
    print(json.dumps(rehearse(public_case, public_case["host"]), indent=2))
