# 1608. What a mission gets by default

## Status

accepted

## Context

With every session in a mission (decision 1600), nine accepted statements written for standing work would also reach every quick prompt, or no longer had a subject once missions became actors (decision 1500). Each carried a note with a narrower reading, and those readings are now settled.

## Decision

1. `manager.mode` defaults to `"none"` for deterministic rule missions, program missions, `until-check` missions, and ephemeral missions under the built-in ephemeral definition. `"judge"` is the default only on standing-work templates created with no handling rules or program (`manager.mission.every`, `manager.mission.self-waking`), is never permitted in the global definition, and may be enabled by the person on any project or mission definition as an optional Stage 4 fallback after rules and any program.
2. The manager's statements on what to do when a trigger wakes a mission (`manager.wake.decides-run`), when a session ends (`manager.end.decides-next`), and when overlapping firings arrived during a session (`trigger.overlap.pending-to-manager`) apply only when a mission runs with an enabled Stage 4 fallback manager and no deterministic rule or program handled the event or Decision. Runs are no longer a concept of missions: the retired statements about runs stay retired, and the proposed statements that named a run name the mission or its sessions.
3. The default daily trigger, and with it the default daily and weekly fuel budgets, go only to a mission created as standing work with no trigger, not to every quick prompt.
4. An ephemeral mission under the built-in ephemeral definition with no rules or program of its own has no fuel budget and is exempt from global and project `fuel.budgets` caps unless opted into a governed mission definition (`mission.fuel.only-missions`, `mission.ephemeral.no-fuel-stop`).
5. A kept mission or a group mission may run several sessions at once, up to its limit. The values of the limits and how a start waits for a slot stay proposed.
6. Before the judge is asked, a rule of a mission that holds the grant to decide approvals may approve an approval request that is one simple command, and the trail names that rule. What counts as one simple command stays proposed.
7. Ultra mode is a scoped setting, not a flag of a mission. Which scopes set it stays proposed.
8. Only a kept mission's definition and summary sync to the person's other devices. What the devices read on demand stays proposed.
9. A mission changes itself by default, and some changes go to the person. Which changes those are stays proposed.

Each accepted text says only what is above. Numbers and mechanisms beyond it stay in proposed statements.

## Alternatives

- Keep a mandatory manager on every self-waking mission: deterministic rule, program, and `until-check` missions would pay two uncached mid-tier model calls per session even when rules or the program already decided the step.
- Allow `manager.mode` in the global definition: one global setting would silently attach LLM fallback turns to unrelated deterministic missions across the host.
- Accept the proposed mechanisms with the narrowings: the limits' values, the matching of a simple command, the scopes of ultra mode, and the list of changes that go to the person would be fixed before anyone has used them.

## Consequences

- Accepted versions updated on 2026-12-13 (owner ruling O1): `manager.mission.every`, `manager.wake.decides-run`, `manager.end.decides-next`, and `trigger.overlap.pending-to-manager`, alongside earlier accepted narrowings `trigger.mission.default`, `mission.fuel.only-missions`, `trigger.overlap.no-second-session`, `approval-request.vapor-answers`, `trail.approval.recorded`, `routing.ultra.mission`, `mission.sync.definition-and-summary`, `mission.sync.kept-only`, and `evolve.self-default`.
- `mission.fuel.default-budgets` keeps its text: it follows the default daily trigger.
- `manager.mission.self-waking` and `mission.ephemeral.no-fuel-stop` gain proposed versions matching the Stage 4 fallback manager default and the global/project fuel-budget exemption for ephemeral sessions.
