# Missions

A mission is standing work that a manager drives and fuel budgets may limit, while the daemon keeps the wake inbox, the run slot, timers, the fuel ledger, and a journal of every change. These statements hold what the owner stated and what other parts of Vapor rely on: the interfaces they read, the compatibility promises, and the safety and privacy properties.

The owner asks that missions be "extremely flexible": the most basic one has a recurring trigger, others are a chain of actions in response to a trigger, and richer ones assign fuel to parts of their work. Whether Vapor should also integrate a local workflow runner with resumption is an open design question in decision 0303.

## The manager

Every mission has a manager: a session on a mid-tier model that takes short turns, decides whether to run when a trigger wakes it, and decides again when a session ends.

spec[manager.mission.every+2]
Every mission MUST have a manager, except an ephemeral mission under the built-in ephemeral definition, with no rules or program of its own, which MUST NOT have one.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- note: With every session in a mission, a manager behind every quick prompt would be a model running where nobody asked for one (decision 1600). Whether any other mission has no manager is the proposed `manager.mission.self-waking`.

spec[manager.mission.self-waking]
A mission MUST have a manager only when a rule or a schedule wakes it on its own; a kept mission that only the person prompts MUST NOT have one.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test
- note: This narrows `manager.mission.every` further and is proposed; until the owner rules, a kept mission has a manager (decision 1600).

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

spec[manager.wake.decides-run]
When a trigger wakes a mission, its manager MUST decide whether to run.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey
- note: Open question for the owner: with missions as actors, a mission has no run, and this statement applies only to a mission that has a manager (`manager.mission.every`). Until the owner rules, this statement stands as written (decision 1600).

spec[manager.end.decides-next]
When a session of a mission ends, the manager MUST decide whether to run again and whether cleanup or a notification is needed.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey
- note: The manager sees the firings that `trigger.overlap.pending-to-manager` reports and decides whether to start another session.
- note: Open question for the owner: with missions as actors, a mission has no run, and this statement applies only to a mission that has a manager (`manager.mission.every`). Until the owner rules, this statement stands as written (decision 1600).

spec[manager.turn.no-terminal]
Every manager turn MUST run as a fresh call with no terminal, and MUST NOT carry a conversation over from an earlier turn.
- status: proposed
- source: decisions/0302-manager-fresh-print-turns.md
- applies: core
- evidence: test

## Manager decisions

The manager chooses and the daemon guarantees: every decision is checked, held to the mission's limits, and applied once, and every wake the manager decides on has a default.

spec[manager.decision.validated+2]
A manager's answer MUST be one of the named choices of the Decision it answers, and Vapor MUST validate it before it has any effect.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[manager.decision.only-manager]
Vapor MUST accept a manager decision only from a manager turn of that mission, and MUST refuse one sent from a working session.
- status: proposed
- source: decisions/0304-one-token-per-caller.md
- applies: core
- evidence: test
- critical: yes

spec[manager.decision.limited]
A manager's decision MUST NOT cause more sessions at once, a higher effort, a larger ultra mode size, more fuel, or a longer wait than the mission allows.
- status: proposed
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: test, model
- critical: yes

spec[manager.decision.ultra-pin]
When a manager names ultra mode on or off for a session, routing MUST NOT change that choice.
- status: proposed
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: test

spec[manager.failure.default]
When a manager cannot produce a valid decision, Vapor MUST apply the mission's default for that wake and record why.
- status: proposed
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: test, model
- critical: yes
- note: With missions as actors, the default is the safe default of the Decision the manager did not answer (`decision.deadline-safe`).

spec[mission.wake.default]
Every kind of wake MUST have a default decision that Vapor applies when the manager gives no valid decision for it.
- status: retired
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: test
- replaced-by: decision.deadline-safe
- note: Retired when missions became actors: what a mission does when no handler answers is the Decision's safe default (decision 1500).

spec[manager.input.labelled]
Text that comes from outside Vapor or from a working session MUST reach the manager labelled as data, apart from its instructions.
- status: proposed
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: test
- critical: yes

spec[manager.owner.first]
A person's command to pause, stop, or end a mission MUST take effect before any manager decision that has not yet been applied.
- status: proposed
- source: decisions/0303-manager-chooses-daemon-guarantees.md
- applies: core
- evidence: model, test

## Wakes and runs

A wake is one recorded reason for a mission to act. A run holds the mission's one slot from the wake that opens it to the manager's decision that closes it.

spec[mission.wake.accounted]
Every recorded wake MUST end as a run it opened, a decision that consumed it, or a recorded skip with a reason.
- status: retired
- source: decisions/0301-wake-inbox-before-action.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: mission.mailbox.no-loss
- note: Retired when missions became actors: every reason to act is a mailbox entry, and `mission.mailbox.no-loss` accounts for each one (decision 1500).

spec[mission.wake.pending]
While a run is open, each trigger's wakes MUST be kept as one pending wake with a count and the first and last times.
- status: retired
- source: decisions/0301-wake-inbox-before-action.md
- applies: core
- evidence: test, model
- replaced-by: mission.mailbox.no-loss
- note: Retired when missions became actors: entries that coalesce are counted by `mission.mailbox.no-loss` (decision 1500).

spec[mission.wake.answer]
When a person answers a question that a mission asked, Vapor MUST wake the mission with the answer, including a mission that was converted while it waited.
- status: proposed
- source: decisions/0301-wake-inbox-before-action.md
- applies: core, forum
- evidence: test
- note: Missions that run today still wake on an answer this way. Once missions run as actors, `forum.needs-you.mission-resumes` replaces it (decision 1500).

spec[mission.run.single]
A mission MUST have at most one open run.
- status: retired
- source: decisions/0300-run-above-session-start.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: limits.parallel.waits
- note: Retired when missions became actors: a mission has no single run slot; its sessions are bounded by its limit on sessions running at once (decision 1500).

spec[mission.run.paused-holds]
A run that is paused for fuel, paused at a usage limit, or in the state needs you MUST stay open.
- status: retired
- source: decisions/0300-run-above-session-start.md
- applies: core
- evidence: test, model
- note: Retired when missions became actors: a mission has no runs to hold open; a paused session stays the mission's child (decision 1500).

spec[mission.start.once]
Each session start and each manager turn MUST happen at most once, across crashes and restarts.
- status: proposed
- source: decisions/0300-run-above-session-start.md
- applies: core
- evidence: model, test
- critical: yes

spec[mission.start.session-id]
Every session start and manager turn in a mission MUST carry the id of the session it starts or continues, so that its fuel and its trail join that session.
- status: proposed
- source: decisions/0300-run-above-session-start.md
- applies: core, trail
- evidence: test

spec[mission.reference.host-qualified]
A reference to a mission or a run that leaves the host running the mission MUST name that host.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core, web, forum, ui
- evidence: test
- note: A mission id is chosen by a person and is unique only on its host. A run id is unique on its own.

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

spec[mission.ultra.guard-in-turn]
While a session in ultra mode runs under a fuel budget, Vapor MUST interrupt its turn when the projected spend of the session and its lanes reaches the session's reserve.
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

spec[mission.fuel.only-missions]
Vapor MUST NOT stop, pause, or refuse a session for fuel outside a mission.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Open question for the owner: with every session in a mission, "outside a mission" no longer occurs. The proposed reading is that an ephemeral mission has no fuel budget, so a plain session is never stopped for fuel (`mission.ephemeral.no-fuel-stop`). Until the owner rules, this statement stands as written (decision 1600).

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
- note: Open question for the owner: with every session in a mission, this could give every quick prompt a daily trigger and fuel budgets. The proposed reading applies it only to a mission created as standing work with no rule; ephemeral and kept missions get neither. Until the owner rules, this statement stands as written (decision 1600).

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
- status: proposed
- source: decisions/0307-reserve-and-fuel-stop.md
- applies: core
- evidence: test, model
- note: This is how missions behave before the upgrade, kept for converted missions. It departs from `mission.fuel.stop` until a person changes each mission, and the owner decides whether that departure stands.

spec[fuel.budget.trial]
A person MAY add a fuel budget on trial, and a budget on trial MUST NOT stop, pause, or refuse a session.
- status: proposed
- source: decisions/0306-fuel-budgets-measured-first.md
- applies: core
- evidence: test
- note: A budget on trial records where it would have stopped a session. Because it stops nothing, it is not one of the fuel budgets that `mission.fuel.stop` binds. The owner decides whether budgets on trial stand.

spec[manager.fuel.share-shown]
Vapor MUST show how much of a mission's fuel its manager used.
- status: proposed
- source: decisions/0306-fuel-budgets-measured-first.md
- applies: core, tui, mac, ios
- evidence: test

## The journal and privacy

The journal records every change to a mission and why. Text that a manager writes stays out of events and trails.

spec[mission.why.answered]
For any mission, Vapor MUST be able to say why its latest run started, did not start, paused, or stopped.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core, tui, mac, ios
- evidence: test, journey

spec[mission.event.lifecycle]
When a run opens, pauses, continues, or closes, Vapor MUST emit an event in the same transaction.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core
- evidence: test

spec[mission.event.no-text]
A mission's lifecycle events MUST NOT carry text that a manager or a session wrote.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core, plugins
- evidence: test

spec[mission.journal.owner-only]
Text that a manager wrote MUST NOT leave the host that runs its mission, except to a device that the relay marks as signed in by the person.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core, web
- evidence: test
- critical: yes

spec[mission.journal.apart-from-trail]
Text that a manager wrote MUST NOT be stored in any trail.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core, trail
- evidence: test

spec[mission.journal.retention]
Journal entries older than the mission's journal retention setting MUST be reduced to their kind, ids, times, and fuel figures.
- status: proposed
- source: decisions/0305-journal-beside-state.md
- applies: core
- evidence: test

## Interfaces and compatibility

Mission data reaches every surface and Field view through named queries. Missions that exist before the upgrade keep their behaviour, and released apps keep working.

spec[mission.status.needs-you-first]
When a mission both needs you and is paused for fuel, every surface MUST show needs you.
- status: proposed
- source: decisions/0308-pause-and-continue-the-same-session.md
- applies: core, tui, mac, ios
- evidence: test

spec[mission.data.named]
Mission state, runs, journal, and fuel MUST be offered as named queries, and mission commands as named actions, so that a Field view can use them.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core, ui
- evidence: test

spec[mission.upgrade.behaviour-kept]
After an upgrade, an existing mission MUST behave as it did before until a person changes it.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core
- evidence: test, journey
- critical: yes
- note: For converted missions this is an exception to the owner's `manager.mission.every`, `manager.wake.decides-run`, `manager.end.decides-next`, `trigger.overlap.pending-to-manager`, and `mission.fuel.stop`. A converted mission keeps its session-led scheduling until a person gives it a manager. The exception waits on the owner's ruling.

spec[mission.upgrade.downgrade-safe]
After a downgrade, an earlier daemon MUST NOT run a converted mission from out-of-date fuel figures.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core
- evidence: test, journey
- critical: yes

spec[mission.compat.earlier-apps]
Released apps MUST keep reading and commanding missions through the earlier wire formats.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core, mac, ios, web
- evidence: test

spec[mission.compat.verbs-kept]
Every earlier mission command and option MUST keep working under its earlier name.
- status: proposed
- source: decisions/0309-missions-v2-beside-v1.md
- applies: core
- evidence: test
