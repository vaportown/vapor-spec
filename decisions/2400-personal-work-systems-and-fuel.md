# 2400. Model reusable workflows and compare Fuel across like work

## Status

proposed

## Context

The same person may run a parallel review, wait for a Decision, or continue a session after a usage limit. A reusable description of each repeatable procedure should outlive any one pane or harness. A reader also wants to know whether today's review used an unusual amount of Fuel and how much the next one might take.

## Decision

Use the canonical mission definition (`definition/1`, decision 1506) for executable behaviour. Use *workflow* (`term[workflow]`) for a reusable procedure a mission can follow, and *mission* for the work the person runs. Every runnable `vapor-workflow/1` package carries its executable definition as canonical RFC 8785 `definition/1` JSON over the typed command vocabulary (decision 1504) and narrowing grant schema (decision 1508), with TOML accepted only as an authoring input that compiles to canonical `definition/1` JSON before packaging; `diagram.json` and `examples.json` accompany `definition/1`, and `diagram.json` must pass deterministic offline structural conformance against `definition/1` (`workflow.package.canonical-definition`): every declared step, child template, rule, directed edge, branch or join condition, requested grant, and declared program command literal corresponds one to one between `diagram.json` and `definition/1` without running a model, so a package diagram can never hide or spoof requested authority. Examples can combine several patterns; give each example one primary purpose in the workflows library (`workflow.library`), and give each step a stable identifier shared by `definition/1`, `diagram.json`, the text alternative, and `examples.json` (`workflow.diagram`, `workflow.example`). A reference to an engine fixture establishes what that engine can replay, while an installed host running the example establishes what a person can use.

Compare like units on the same price basis. Make the reference population visible. A turn can use other turns in the session as specified in `session.stats.turn-relative`. A chapter can use completed chapters across the person's available trails. Deduplicate logical observations after sync or handoff. Show ranks only for sufficiently populated groups. For equal observations use their middle rank. Label partial usage while work is running. Account for limits in absolute Fuel, including any reservations the limit enforces.

For planned work, start with historical examples comparable by work kind and routing choice. Keep the class available at dispatch separate from labels learned at completion. Use an earlier-only baseline and track median absolute error and interval coverage with their denominators. Report per-class quality and the share of runs with a known outcome. A passing check, person acceptance, and a judge's opinion answer different questions. If a judge is enabled, budget it, sample across work kinds including ordinary successes, and compare judgments against independent known outcomes before relying on them. Improving the next forecast may only require a better comparison group.

## Alternatives

- A separate workflow execution DSL beside `definition/1`. Rejected because it creates a second execution and grant contract and lets preview diagrams drift from what the mission kernel runs.
- Normalizing a gauge against the largest observation. Rejected because one expensive run obscures differences among everyday sessions and missions.

## Consequences

- `mission.system.library`, `mission.system.example`, and `mission.system.diagram` are renamed to `workflow.library`, `workflow.example`, and `workflow.diagram` (owner ruling O4, 2026-12-13), while `mission.system.*` statements from decision 0914 continue to name derived-work system missions.
- An unpriced turn, a new installation, a stopped session, and completed work with zero usage each have a distinct presentation. Figures for active work update as usage arrives, and a forecast with too little evidence omits the prediction rather than guessing.
