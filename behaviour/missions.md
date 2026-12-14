# Missions

A mission is any unit of work, from a one-off session to standing work. Standing work with no handling rules or program gets a manager by default, and a person may enable a manager as an optional fallback stage on a project or mission, while the daemon keeps the mailbox, timers, the fuel ledger, and a journal of every change. These statements hold what the owner stated and what other parts of Vapor rely on: the interfaces they read, the compatibility promises, and the safety and privacy properties.

The owner asks that missions be "extremely flexible": the most basic one has a recurring trigger, others run a chain of rules or a reusable workflow in response to events, and richer ones assign fuel to parts of their work.

## The manager

A manager is an optional fallback stage on a mid-tier model that takes short, stateless helper turns when no rule or program of the mission handles an event or Decision.

spec[manager.mission.every+4]
A mission with handling rules, a program, a declared check, or the built-in ephemeral definition MUST have no manager by default. Vapor MUST enable a manager by default only for standing work created with no handling rules or program, MUST refuse a manager setting in the global definition, and MUST let a person enable a manager on a project or mission as an optional fallback stage.
- status: accepted
- source: owner 2026-12-13
- applies: core
- evidence: test
- note: `manager.mode` defaults to `"none"` for rule, program, `until-check`, and ephemeral missions, defaults to `"judge"` only on standing-brief templates with no handling rules or program, and runs as Stage 4 fallback when enabled on a project or mission (decision 1608).

spec[manager.mission.self-waking+3]
Vapor MUST count a mission as standing work that wakes on its own when a rule or schedule can wake it without the person, and MUST default its manager mode to active only when the mission is created for standing work with no handling rules, program, or declared check of its own.
- status: proposed
- source: decisions/1608-what-a-mission-gets-by-default.md
- applies: core
- evidence: test

spec[manager.model.mid-tier]
A manager MUST use a mid-tier model, chosen by a routing rule that applies only to managers.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Owner: "a session using a midtier model, neon/sol/opus (we should have a specific routing rule around this)". `routing.rule.manager` is that rule.

spec[manager.turn.short]
Every manager turn MUST end within the time, input size, and answer size limits that Vapor sets for manager turns.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, budget
- note: Owner: "it should only take short turns."

spec[manager.fuel.counted]
The fuel a manager uses MUST be measured and MUST count against its mission's fuel budgets.
- status: accepted
- source: owner 2026-12-07
- applies: core, trail
- evidence: test

spec[manager.wake.decides-run+3]
When a trigger wakes a mission that has an enabled fallback manager and no rule or program of the mission handles the entry, the manager MUST decide whether to start a session.
- status: accepted
- source: owner 2026-12-13
- applies: core
- evidence: test, journey

spec[manager.end.decides-next+3]
When a session ends in a mission that has an enabled fallback manager and no rule or program of the mission handles the exit or Decision, the manager MUST decide whether to start another session and whether cleanup or a notification is needed.
- status: accepted
- source: owner 2026-12-13
- applies: core
- evidence: test, journey
- note: The manager sees the firings that `trigger.overlap.pending-to-manager` reports and decides whether to start another session.

spec[manager.turn.no-terminal+2]
Every manager turn MUST run as a stateless, tool-free helper call with no terminal, no carried conversation from an earlier turn, and no session id in any trail.
- status: proposed
- source: decisions/0302-manager-fresh-print-turns.md
- applies: core, trail
- evidence: test

## Manager decisions

The manager chooses and the daemon guarantees: every decision is validated, held to the mission's limits and grants, and applied once.

spec[manager.decision.validated+2]
A manager's answer MUST be one of the named choices of the Decision it answers, and Vapor MUST validate it before it has any effect.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[manager.decision.only-manager+2]
Vapor MUST accept a manager decision only from the daemon's own tool-free manager helper call for that mission without passing any bearer token to the model, MUST refuse one sent from a working session, and MUST stamp every manager-produced effect with manager origin rather than kernel origin so caller and grant checks apply.
- status: proposed
- source: decisions/0304-one-token-per-caller.md
- applies: core
- evidence: test, model
- critical: yes

spec[manager.decision.limited]
A manager's decision MUST NOT cause more sessions at once, a higher effort, a larger ultra mode size, more fuel, or a longer wait than the mission allows.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test, model
- critical: yes

spec[manager.decision.ultra-pin]
When a manager names ultra mode on or off for a session, routing MUST NOT change that choice.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[manager.failure.default]
When a manager cannot produce a valid decision, Vapor MUST apply the mission's default for that wake and record why.
- status: retired
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: decision.deadline-safe
- note: Retired when missions became actors: a failed manager stage falls through to the person (`decision.fall-through`), and an unanswered Decision takes its safe default (`decision.deadline-safe`).

spec[mission.wake.default]
Every kind of wake MUST have a default decision that Vapor applies when the manager gives no valid decision for it.
- status: retired
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- replaced-by: decision.deadline-safe
- note: Retired when missions became actors: what a mission does when no handler answers is the Decision's safe default (decision 1500).

spec[manager.input.labelled]
Text that comes from outside Vapor or from a working session MUST reach the manager labelled as data, apart from its instructions.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[manager.owner.first]
A person's command to pause, stop, or end a mission MUST take effect before any manager decision that has not yet been applied.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: model, test
- replaced-by: mission.mailbox.control-first
- note: Retired when missions became actors: control entries jump the mailbox (`mission.mailbox.control-first`) and ending a mission withdraws open Decisions (`decision.answer.conditional`).

## Wakes

A wake is one recorded reason for a mission to act. Runs are no longer a concept of missions: the statements about them are retired, and a mission's sessions are bounded by its limit on sessions running at once.

spec[mission.wake.accounted]
Every recorded wake MUST end as a run it opened, a decision that consumed it, or a recorded skip with a reason.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: mission.mailbox.no-loss
- note: Retired when missions became actors: every reason to act is a mailbox entry, and `mission.mailbox.no-loss` accounts for each one (decision 1500).

spec[mission.wake.pending]
While a run is open, each trigger's wakes MUST be kept as one pending wake with a count and the first and last times.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- replaced-by: mission.mailbox.no-loss
- note: Retired when missions became actors: entries that coalesce are counted by `mission.mailbox.no-loss` (decision 1500).

spec[mission.wake.answer]
When a person answers a question that a mission asked, Vapor MUST wake the mission with the answer, including a mission that was converted while it waited.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core, forum
- evidence: test
- replaced-by: forum.needs-you.mission-resumes
- note: Retired when missions became actors: `forum.needs-you.mission-resumes` delivers the answer into the mission's mailbox (decision 1500).

spec[mission.run.single]
A mission MUST have at most one open run.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: limits.parallel.waits
- note: Retired when missions became actors: a mission has no single run slot; its sessions are bounded by its limit on sessions running at once (decision 1500).
- note: Runs are no longer a concept of missions, so this stays retired (decision 1608).

spec[mission.run.paused-holds]
A run that is paused for fuel, paused at a usage limit, or in the state needs you MUST stay open.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: test, model
- note: Retired when missions became actors: a mission has no runs to hold open; a paused session stays the mission's child (decision 1500).
- note: Runs are no longer a concept of missions, so this stays retired (decision 1608).

spec[mission.start.once]
Each session start and each manager turn MUST happen at most once, across crashes and restarts.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core
- evidence: model, test
- critical: yes
- replaced-by: journal.key-stable
- note: Retired when missions became actors: effect idempotency (`journal.key-stable`), single session start in flight (`mission.supervision.one-start-in-flight`), and model-call recording (`journal.model-call-once`) enforce at-most-once execution.

spec[mission.start.session-id]
Every session start and manager turn in a mission MUST carry the id of the session it starts or continues, so that its fuel and its trail join that session.
- status: retired
- source: decisions/1500-missions-are-supervised-actors.md
- applies: core, trail
- evidence: test
- replaced-by: manager.fuel.counted
- note: Retired because manager turns are stateless helper calls with no session id in a trail (`manager.turn.no-terminal`), while child sessions keep their own trail identity and manager fuel is metered from helper receipts (`manager.fuel.counted`).

spec[mission.reference.host-qualified+2]
A reference to a mission that leaves the host running the mission MUST name that host.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core, web, forum, ui
- evidence: test
- note: A mission id is unique only on its host. Runs are no longer a concept of missions (decision 1608).

## Sessions in a mission

A session in a mission can pause for fuel or at a usage limit and continue later as the same session.

spec[mission.session.continues]
When fuel replenishes, a session that paused for fuel MUST continue as the same session with the same trail.
- status: accepted
- source: owner 2026-12-07
- applies: core, trail
- evidence: test, model, journey

spec[mission.session.limit-pause]
When a session in a mission reaches a usage limit and no harness can take it, the session MUST pause and MUST continue when a harness is ready.
- status: proposed
- source: decisions/0308-pause-and-continue-the-same-session.md
- applies: core
- evidence: test, model
- note: Outside a mission, `session.rotation.none-left` puts such a session in needs you. Inside a mission this statement applies instead, because no person has to act.

spec[mission.session.stop-kept]
A session MUST NOT be able to cancel or delay a stop that Vapor has requested for it.
- status: proposed
- source: decisions/0304-one-token-per-caller.md
- applies: core
- evidence: test
- critical: yes
- note: The fuel figure behind a stop is the daemon's alone: `fuel.session.running`.

spec[mission.ultra.guard-in-turn+2]
While a session in ultra mode runs under a fuel budget, Vapor MUST trigger a graceful turn interrupt with a bounded settlement grace window when observed and projected spend across the session and its lanes reaches the session's reserve, accounting for discrete provider usage reporting increments and recording any post-interrupt overshoot against the next budget refill.
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test, model
- critical: yes
- note: This is the stop protocol that `session.ultra.fuel-guard` cites.
- note: Interrupting on projected spend can stop a turn before it crosses the budget, which goes beyond the owner's `mission.fuel.stop`. The owner decides.

## Fuel

Fuel limiting happens only inside missions. A mission measures every session and manager turn, and its fuel budgets are optional.

The owner's text leaves one sentence unfinished: "if it finishes and there's remaining fuel." What a mission does when a session finishes with fuel left in its budgets, for example whether the manager starts more work, waits for the owner.

spec[mission.fuel.optional]
A mission MUST work with no fuel budget.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey

spec[mission.fuel.only-missions+2]
A session in an ephemeral mission under the built-in ephemeral definition, with no rules or program of its own, MUST have no fuel budget, and Vapor MUST NOT stop, pause, or refuse it for fuel.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- note: That the built-in ephemeral definition itself carries no fuel budget is the proposed `mission.ephemeral.no-fuel-stop` (decision 1608).

spec[mission.fuel.stop]
While a session runs in a mission, when a turn crosses the mission's fuel budget, the session MUST stop.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- critical: yes

spec[mission.fuel.daily-weekly]
A mission MUST be able to have a daily fuel budget and a weekly fuel budget together, and both MUST bind.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model

spec[mission.fuel.parts]
A mission MUST be able to give a fuel budget to one part of its work.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[mission.fuel.tune]
A person MUST be able to change a mission's fuel budgets at any time.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey

spec[mission.fuel.default-budgets]
When Vapor gives a mission its default daily trigger, it MUST also give the mission a daily fuel budget and a weekly fuel budget.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey
- note: Owner: the default kind of trigger "runs daily, and has reasonably daily + weekly fuel budgets that cap it." The owner also says "setting a fuel budget should be optional", so a person can remove them (`mission.fuel.optional`, `mission.fuel.tune`). Their starting limits wait on the owner.
- note: Only a mission created as standing work gets the default daily trigger (`trigger.mission.default`), and so these budgets; a quick prompt gets neither (decision 1608).
- note: `standing work` is defined in the glossary.

spec[mission.fuel.none-by-default]
When a person creates a mission without naming a fuel budget, the mission MUST have none.
- status: retired
- source: decisions/0306-fuel-budgets-measured-first.md
- applies: core, tui, mac, ios
- evidence: test, journey
- replaced-by: mission.fuel.default-budgets
- note: Retired because it contradicted the owner's default daily mission with daily and weekly fuel budgets.

spec[fuel.reserve.within-budgets]
A session start's reserve MUST NOT exceed the fuel left in any fuel budget that covers it.
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test, model
- critical: yes

spec[fuel.reserve.stop]
When a session's spend in a mission reaches its reserve, Vapor MUST stop the session.
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test, model
- critical: yes
- note: Because the reserve never exceeds what a covering fuel budget has left, this stop comes at or before the crossing in `mission.fuel.stop`. Stopping before a turn crosses the budget goes beyond the owner's statement, so it waits on the owner.

spec[fuel.budget.reserved]
Sessions that run at the same time MUST NOT be able to spend the same fuel.
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: model, test
- critical: yes

spec[fuel.budget.metered-only]
A fuel budget that stops MUST let a session start only on a harness whose fuel Vapor can measure while it runs, unless a person allowed otherwise for that mission.
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test
- note: The router applies this when it filters offers for a mission.

spec[fuel.budget.debt]
A fuel budget converted from an earlier mission MAY let a session finish past its limit, and while it is in excess the mission MUST NOT start new work.
- status: retired
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test, model
- replaced-by: mission.fuel.stop
- note: Retired pre-actor converted-mission debt exception so `mission.fuel.stop` binds on every active fuel budget.

spec[fuel.budget.trial]
A person MAY add a fuel budget on trial, and a budget on trial MUST NOT stop, pause, or refuse a session.
- status: retired
- source: decisions/0306-fuel-budgets-measured-first.md
- applies: core
- evidence: test
- note: Retired pre-actor trial-budget exception to `mission.fuel.stop`; budgets are previewed by replaying recorded history instead (decision 0306).

spec[manager.fuel.share-shown]
Vapor MUST show how much of a mission's fuel its manager used.
- status: proposed
- source: decisions/0306-fuel-budgets-measured-first.md
- applies: core, tui, mac, ios
- evidence: test

## The journal and privacy

The journal records every change to a mission and why. Text that a manager writes stays out of events and trails.

spec[mission.why.answered+2]
For any mission, Vapor MUST be able to say why it last started a session, did not start one, paused, or stopped.
- status: retired
- source: decisions/1502-journal-beside-state.md
- applies: core, tui, mac, ios
- evidence: test, journey
- replaced-by: describe.why
- note: Retired when missions became actors: `describe.why` explains what a mission did last from its step and effect journal (decision 1509).

spec[mission.event.lifecycle+2]
When a mission starts, pauses, continues, or ends, Vapor MUST emit an event in the same transaction.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test

spec[mission.event.no-text]
A mission's lifecycle events MUST NOT carry text that a manager or a session wrote.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core, plugins
- evidence: test

spec[mission.journal.owner-only]
Text that a manager wrote MUST NOT leave the host that runs its mission, except to a device that the relay marks as signed in by the person.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core, web
- evidence: test
- critical: yes

spec[mission.journal.apart-from-trail]
Text that a manager wrote MUST NOT be stored in any trail.
- status: proposed
- source: decisions/1502-journal-beside-state.md
- applies: core, trail
- evidence: test

spec[mission.journal.retention]
Journal entries older than the mission's journal retention setting MUST be reduced to their kind, ids, times, and fuel figures.
- status: retired
- source: decisions/1502-journal-beside-state.md
- applies: core
- evidence: test
- replaced-by: journal.retention
- note: Replaced by `journal.retention` in `mission-actors.md` so retention preserves unresolved unknown effects until settled or deleted (decision 1502).

## Interfaces and compatibility

Mission data reaches every surface and Field view through named queries, and released apps and earlier CLI verbs keep working.

spec[mission.status.needs-you-first]
When a mission both needs you and is paused for fuel, every surface MUST show needs you.
- status: proposed
- source: decisions/0308-pause-and-continue-the-same-session.md
- applies: core, tui, mac, ios
- evidence: test

spec[mission.data.named+2]
Mission state, journal, and fuel MUST be offered as named queries, and mission commands as named actions, so that a Field view can use them.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core, ui
- evidence: test

spec[mission.upgrade.behaviour-kept]
After an upgrade, an existing mission MUST behave as it did before until a person changes it.
- status: retired
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test, journey
- critical: yes
- replaced-by: mission.migrate.additive
- note: Retired so converted missions follow the supervised actor model and `mission.fuel.stop` without a separate session-led scheduler exception, while `mission.migrate.additive` preserves additive migration and released-app routes (decision 1600).

spec[mission.upgrade.downgrade-safe]
After a downgrade, an earlier daemon MUST NOT run a converted mission from out-of-date fuel figures.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test, journey
- critical: yes

spec[mission.compat.earlier-apps]
Released apps MUST keep reading and commanding missions through the earlier wire formats.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core, mac, ios, web
- evidence: test

spec[mission.compat.verbs-kept]
Every earlier mission command and option MUST keep working under its earlier name.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test
