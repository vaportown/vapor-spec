# Missions as actors

Every session belongs to a mission, and a mission is a small supervised actor: it has an address, a state, a mailbox, a pinned definition, a journal, and children. Its logic is a step from one mailbox entry and the current state to a new state and a list of effects, which the daemon carries out and records before and after. This file covers the actor, its mailbox, its steps, supervision, the journal of effects, the one vocabulary of commands, and the limits that apply to every mission. The Decision, definitions, self-change, grants, and describe are in `decisions-and-grants.md` and `definitions.md`.

## The actor

A mission has a minted id and an address in the reference grammar. Which mission a session belongs to is a record, never a property of the session's id.

spec[mission.every-session]
Every session MUST belong to exactly one mission; a session started without one MUST get an ephemeral mission with the default definition.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[mission.id.minted]
A mission's id MUST be minted once by the host that creates it and MUST NOT be reused.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test

spec[mission.address.reference]
A mission MUST be addressable as `mission/<id>` in the reference grammar, with `@<host>` naming the host that runs it.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test

spec[mission.membership.not-from-id]
Vapor MUST NOT decide whether a session belongs to a mission from the form of the session's id.
- status: proposed
- source: decisions/1601-membership-in-stays.md
- applies: core, mac
- evidence: test

## The mailbox

Every reason for a mission to act is first an entry in its mailbox. Control entries from the person go first; everything else is taken in the order it became ready.

spec[mission.mailbox.recorded-first]
Every reason for a mission to act MUST be recorded in its mailbox before anything acts on it.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.mailbox.ordered]
A mission MUST consume its mailbox entries one at a time, control entries first, otherwise in the order they became ready.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.mailbox.control-first]
A person's pause, resume, end, and move MUST take effect before any other pending entry of the mission.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.mailbox.no-loss]
Every accepted mailbox entry MUST end consumed by one step or dropped with a recorded reason, and coalescing MUST count every occurrence it folds.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.mailbox.bounded]
A mission's mailbox MUST be bounded, and occurrences past the bound MUST be counted in an overflow entry.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test

spec[mission.mailbox.publish-never-waits]
Recording an event MUST NOT wait on any mission's mailbox, and no kernel transaction MUST hold the store for longer than its time cap.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, budget

spec[mission.mailbox.scoped]
A mission's rules MUST receive only events about the mission, its children, and records scoped to it, unless the person granted a wider scope.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test
- critical: yes

spec[mission.mailbox.held-firings]
While a mission is waiting for fuel or is at its limit on sessions running at once, matching rule firings MUST enter the mission's mailbox in the held state rather than being dropped at match time. Held firings MUST coalesce by firing key under the rule's overlap policy and expire by the rule's age limit before acting if still undelivered.
- status: proposed
- source: decisions/1807-rules-that-keep-failing-pause.md
- applies: core
- evidence: test, model
- critical: yes

## Steps

A step is computed outside any transaction and committed in one short transaction, conditional on the mission's revision. Here "step" means a mission step, not a step inside a turn.

spec[mission.step.one-at-a-time]
A mission MUST run at most one step at a time.
- status: proposed
- source: decisions/1501-one-step-one-transaction.md
- applies: core
- evidence: test, model

spec[mission.step.atomic]
A step MUST commit its new state, the consumed entry, its journal row, and its effect intents in one transaction, or none of them.
- status: proposed
- source: decisions/1501-one-step-one-transaction.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.revision.rises]
A mission's revision MUST never fall and MUST rise in every transaction that changes what a step reads, and it MAY rise by more than one in one transaction.
- status: proposed
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core
- evidence: test, model

spec[mission.step.pure-handlers]
A step's result MUST depend only on the mission's state, the entry, and its definitions; a model MUST NOT be called inside a step.
- status: proposed
- source: decisions/1501-one-step-one-transaction.md
- applies: core
- evidence: test

spec[mission.step.aborted-retried]
A step that cannot be computed MUST commit nothing but its record, and after three attempts the mission MUST pause and ask the person.
- status: proposed
- source: decisions/1501-one-step-one-transaction.md
- applies: core
- evidence: test

spec[mission.step.limits]
Vapor MUST bound the effects per step, the state size, and the steps per mission per minute and per hour, and no definition MUST be able to raise those ceilings.
- status: proposed
- source: decisions/1501-one-step-one-transaction.md
- applies: core
- evidence: test

## Children and supervision

The daemon supervises missions, and missions supervise their sessions and child missions. A lost session is restarted only once its old process is seen to be gone, and a mission that is ending starts nothing.

spec[mission.child.one-parent]
Every session and child mission MUST have exactly one parent mission at any time.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.child.events]
A child's start, pause, resumption, exit, loss, stall, and deadline MUST each reach its parent once, as a mailbox entry.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.supervision.no-silent-kill]
Vapor MUST NOT stop a child because it stalled or passed its deadline unless the mission's handlers or the person chose to.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test

spec[mission.supervision.lost-observed]
Vapor MUST NOT restart a lost session until it has observed that the session's previous process is gone.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.supervision.restart-limit]
A child MUST NOT be restarted automatically more than its limit within its window, and each restart MUST count against the mission's start limits and fuel.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.supervision.unknown-no-restart]
A child whose start has an unknown outcome MUST NOT be restarted automatically.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

spec[mission.supervision.one-start-in-flight]
A session child MUST have at most one start in flight, from when the start is planned until the session reports, and the session's own report MUST count as the start's result.
- status: proposed
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core
- evidence: test, model

spec[mission.end.no-orphan]
A mission MUST NOT end while a session it started may still be running; a session not observed gone MUST be handed to the root supervisor with a Decision for the person.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.end.no-start-while-ending]
Once a mission has begun to end, Vapor MUST NOT start or restart any session for it.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.end.entries-closed]
When a mission ends, every waiting entry about a session of it that already ended MUST be dropped with the mission's end as the recorded reason, in the same transaction, and MUST NOT be passed to the root supervisor.
- status: proposed
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core
- evidence: test, model

spec[mission.ephemeral.ends-with-children+2]
An ephemeral mission MUST end when its last session ends or leaves and no entry about its sessions is still waiting, Vapor MUST NOT restart its sessions automatically, and no definition MUST be able to change either.
- status: proposed
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core
- evidence: test
- critical: yes

spec[mission.root.supervises]
One mission's failure MUST NOT stop another mission or the daemon; Vapor MUST pause the failing mission and ask the person.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test

spec[mission.restart.rebuild-from-records]
After a restart, Vapor MUST rebuild every mission from its stored records, settle effects that were started, and deliver what changed while it was stopped, without replaying the event log.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes

spec[mission.restart.no-step-twice]
A committed step MUST NOT run again.
- status: proposed
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model

## The journal of effects

The journal sits beside a mission's state and is not its source: recovery reads it to settle effects, and people and agents read it to learn why. An effect whose outcome is not known is never carried out again automatically.

spec[journal.step-recorded]
Every committed step and every aborted attempt MUST be recorded with the entry, the definition, the handler, and its effects.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test

spec[journal.intent-first]
Vapor MUST record an effect's intent before the effect touches anything outside the step's transaction.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model
- critical: yes

spec[journal.three-results]
Every effect MUST end as ok, failed, or unknown, and a result once written MUST change only from unknown, with its evidence.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model

spec[journal.unknown-no-repeat]
Vapor MUST NOT carry out again automatically an effect whose outcome is unknown.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test, model
- critical: yes

spec[journal.failed-fenced]
Vapor MUST record an outside effect as failed from an observation only when it has also made the request impossible to carry out, and otherwise MUST record it unknown.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model
- critical: yes

spec[journal.unknown-pending]
While an effect's outcome is unknown, until it is resolved as happened or not happened or the person retries it, Vapor MUST refuse a new effect of the same command on the same subject from the same mission.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model
- critical: yes

spec[decision.uncertain.person-did-not]
For an effect that is not repeat-safe, only the person MUST be able to answer that it did not happen or that it should be retried.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model
- critical: yes

spec[journal.key-stable]
An effect MUST carry a key that a re-run of the same step reproduces, and an effect with a key already recorded MUST NOT be carried out again.
- status: proposed
- source: decisions/1503-effects-recorded-before-and-after.md
- applies: core
- evidence: test, model
- critical: yes

spec[journal.model-call-once]
A model call made for a mission MUST be recorded with its inputs and answer and MUST NOT be sent again for the same step.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test, model

spec[journal.not-authority]
No step MUST read the journal to decide; the journal MUST be read only to settle effects at recovery and to explain.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test

spec[journal.retention+2]
The journal MUST be bounded by stated retention rules, MUST retain every unresolved unknown effect until it is resolved or its mission is deleted, and during compaction MUST keep at least the last `N` committed program steps alongside the latest mission snapshot so engine cutover replay has deterministic step history.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test

spec[mission.journal.on-demand]
The person's own signed-in devices MAY read a mission's journal from the host that runs it, on demand while that host is online.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test

spec[effect.start.deadline]
A session that an effect starts MUST attach within the launch deadline, measured from when the start was recorded as started or from the daemon's start if that is later; otherwise Vapor MUST record the start's outcome as unknown and ask the person with a Decision.
- status: proposed
- source: decisions/1806-one-rule-for-each-limit.md
- applies: core
- evidence: test
- critical: yes

## One vocabulary

People, agents, rules, programs, and managers issue the same typed commands. A definition refers to values by path and never holds an expression.

spec[vocabulary.one-schema]
Every command a person, an agent, a rule, a program, or a manager can issue MUST come from one typed vocabulary.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[vocabulary.person-commands-are-entries]
A command sent to a mission by a person or an agent MUST be carried out as an effect of the mission's step, recorded in its journal with its writer.
- status: proposed
- source: decisions/1504-one-typed-vocabulary.md
- applies: core
- evidence: test

spec[vocabulary.versioned]
A definition MUST name its vocabulary version, and a change that removes or alters a command's meaning MUST be a new version.
- status: proposed
- source: decisions/1504-one-typed-vocabulary.md
- applies: core
- evidence: test

spec[vocabulary.reference-not-expression]
A definition MAY refer to a value of the event or state by path, and MUST NOT contain expressions.
- status: proposed
- source: decisions/1504-one-typed-vocabulary.md
- applies: core
- evidence: test

spec[vocabulary.no-event-text-in-prompts]
A definition's references MUST NOT place text from an event or from a mission's state into a prompt, a question, or any other text that a model or a terminal receives.
- status: proposed
- source: decisions/1504-one-typed-vocabulary.md
- applies: core
- evidence: test
- critical: yes

spec[vocabulary.timer.one-shot]
A timer command in the mission vocabulary MUST arm a one-shot timer only; recurring schedules MUST live exclusively on declarative schedule rules in definitions.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- note: `timer.set@1` is one-shot; recurring schedules belong to declarative `MissionSchedule` entries on definitions.

## Limits on sessions

One rule each for how many sessions run at once, in a mission and on a host.

spec[limits.parallel.waits]
When a start would exceed its mission's limit on sessions running at once, or the host's limit on sessions no person started, the start MUST wait and MUST be carried out in firing order when a slot frees, never dropped.
- status: proposed
- source: decisions/1806-one-rule-for-each-limit.md
- applies: core
- evidence: test
- note: Incoming rule firings that match while the mission is at its parallel-session limit or waiting for fuel are held and coalesced in the mailbox with per-rule age expiry (`mission.mailbox.held-firings`, `rule.expire.undelivered`).

## Decision projection and kernel cutover

spec[mission.decision.one-way-projection+2]
For kernel-owned Decisions, the kernel Decision table MUST be the sole lifecycle authority and MUST write its notification projection row inside the same SQLite transaction. Notification answers MUST route through the kernel's first-wins conditional answer transaction, while notification snooze and acknowledge metadata MAY update unresolved projection rows (`state != 'resolved'`) without extending the Decision deadline or recording an answer.
- status: proposed
- source: decisions/1510-decision-notification-bridge-and-kernel-cutover.md
- applies: core
- evidence: test
- critical: yes

spec[mission.kernel.cutover-gates]
The mission actor kernel MUST NOT become the default runtime until store-backed crash-recovery simulation against real SQLite, dual-route decision answer parity, and shadow-to-on soak checks all pass.
- status: proposed
- source: decisions/1510-decision-notification-bridge-and-kernel-cutover.md
- applies: core
- evidence: test
- critical: yes

spec[limits.unattended.host]
Vapor MUST bound, with one host-wide setting, the number of sessions running at once that an effect started rather than a person's gesture.
- status: proposed
- source: decisions/1806-one-rule-for-each-limit.md
- applies: core
- evidence: test
