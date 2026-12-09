# 1608. What a mission gets by default

## Status

accepted

## Context

With every session in a mission (decision 1600), nine accepted statements written for standing work would also reach every quick prompt, or no longer had a subject once missions became actors (decision 1500). Each carried a note with a narrower reading, and those readings are now settled.

## Decision

1. A mission that wakes on its own has a manager, and one that does not, such as a kept mission that never wakes on its own, has none. What counts as waking on its own stays proposed.
2. The manager's statements on what to do when a trigger wakes a mission and when a session ends apply only to a mission that has a manager. Runs are no longer a concept of missions: the retired statements about runs stay retired, and the proposed statements that named a run now name the mission or its sessions.
3. The default daily trigger, and with it the default daily and weekly fuel budgets, go only to a mission created as standing work, not to every quick prompt.
4. A plain session, an ephemeral mission under the built-in ephemeral definition with no rules or program of its own, has no fuel budget.
5. A kept mission or a group mission may run several sessions at once, up to its limit. The values of the limits and how a start waits for a slot stay proposed.
6. Before the judge is asked, a rule of a mission that holds the grant to decide approvals may approve an approval request that is one simple command, and the trail names that rule. What counts as one simple command stays proposed.
7. Ultra mode is a scoped setting, not a flag of a mission. Which scopes set it stays proposed.
8. Only a kept mission's definition and summary sync to the person's other devices. What the devices read on demand stays proposed.
9. A mission changes itself by default, and some changes still go to the person. Which changes those are stays proposed.

Each accepted text says only what is above. Numbers and mechanisms beyond it stay in proposed statements.

## Alternatives

- Keep the earlier texts: every quick prompt would get a manager, a daily trigger, and fuel budgets, and several statements would describe runs that no longer exist.
- Accept the proposed mechanisms with the narrowings: the limits' values, the matching of a simple command, the scopes of ultra mode, and the list of changes that go to the person would be fixed before anyone has used them.

## Consequences

- New accepted versions: `manager.mission.every`, `manager.wake.decides-run`, `manager.end.decides-next`, `trigger.overlap.pending-to-manager`, `trigger.mission.default`, `mission.fuel.only-missions`, `trigger.overlap.no-second-session`, `approval-request.vapor-answers`, `trail.approval.recorded`, `routing.ultra.mission`, `mission.sync.definition-and-summary`, and `evolve.self-default`.
- `mission.sync.kept-only` becomes accepted with its text unchanged.
- `mission.fuel.default-budgets` keeps its text: it follows the default daily trigger.
- `mission.wake.answer` stays proposed: a wake is still a mailbox entry, and the statement does not name a run.
- New proposed versions remove runs from `mission.reference.host-qualified`, `mission.why.answered`, `mission.event.lifecycle`, and `mission.data.named`, and `manager.mission.self-waking` now says what counts as waking on its own.
