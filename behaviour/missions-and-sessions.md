# Missions and sessions

Missions and sessions are one model shown in one list. A prompt that names no mission makes an ephemeral mission with one session, and it looks and behaves as that session does today. A person can keep it as a mission, add a session to another mission, or split one out. A kept mission is a stable domain for a kind of work: new work can be prompted into it, and its routing, rules, and views apply to every session in it.

## One model

Every session has exactly one parent mission at any time. Membership is a record of stays beside the session, never a field of the session record that released apps read.

spec[mission.ephemeral.from-prompt]
A prompt, a terminal session, or a trigger's start that names no mission MUST create an ephemeral mission with the built-in ephemeral definition and one session.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.ephemeral.looks-like-session]
An ephemeral mission that has had at most one session MUST be shown as that session, in the state that session would show today, with no mission name or mission controls; only its ending or a decision waiting on the person may change that state.
- status: proposed
- source: decisions/1602-a-mission-is-drawn-by-its-shape.md
- applies: mac, ios, tui, core
- evidence: test, journey

spec[mission.ephemeral.reopens]
An ended ephemeral mission MUST reopen when the person resumes its session, and MUST NOT be reopened by a rule, a program, or a manager.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.ephemeral.lifetime]
An ephemeral mission's record and membership MUST be kept as long as its last session record, and removed only by the same act that removes that record.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.ephemeral.no-fuel-stop]
The built-in ephemeral definition MUST have no fuel budget.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.ephemeral.no-manager]
An ephemeral mission under the built-in ephemeral definition, with no rules or program of its own, MUST NOT have a manager.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- note: A plain session does not wake on its own, so `manager.mission.every` also gives it no manager (decision 1608).

spec[mission.ephemeral.built-in-definition]
The built-in ephemeral definition MUST hold no rules and no program.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.ephemeral.no-standing-work]
A mission that is not kept MUST NOT restart its sessions, and MUST NOT add an action outside Vapor by its own change without the person's answer.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.membership.by-sequence]
Vapor MUST attribute each event about a session to the mission the session belonged to when the event was recorded.
- status: proposed
- source: decisions/1601-membership-in-stays.md
- applies: core
- evidence: test, model

spec[mission.membership.conversation]
All session records that continue one conversation in a mission MUST belong to the same mission, and a keep, move, or split MUST act on all of them together.
- status: proposed
- source: decisions/1601-membership-in-stays.md
- applies: core
- evidence: test, model

spec[mission.record.legacy-untouched]
The mission a session belongs to MUST NOT be written into the legacy session record or its facets.
- status: proposed
- source: decisions/1601-membership-in-stays.md
- applies: core
- evidence: test

## Keep, move, and split

Keeping a session turns its ephemeral mission into a kept one in place. Moving a session changes its parent on the same host without touching its harness. A session that leaves a mission joins a new one in the same act.

spec[mission.keep.no-copy]
Turning a session into a mission MUST keep the session's mission, ids, trail, journal, and running harness, and MUST NOT start or copy anything.
- status: accepted
- source: owner 2026-12-09
- applies: core, mac, ios, tui
- evidence: test, journey

spec[mission.move.no-restart]
Adding a session to another mission MUST NOT restart, interrupt, or type into its harness, except for one note at its next turn boundary when the mission's definition asks for it.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test, journey

spec[mission.move.applies]
After a move, open decisions about the session, except those about an uncertain outcome, MUST be withdrawn in the old mission and asked again in the new one in the same act; the new mission's rules MUST apply from the next event, its grants from the next request, its routing from the next launch decision, and its fuel budgets to fuel spent after the move.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test

spec[mission.move.same-host]
A session MUST be able to move only into a mission on its own host.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test

spec[mission.move.preview]
Every interface MUST show what a move changes (rules, routing, fuel, whether the mission changes itself, what happens to the old mission) before the person confirms it.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: mac, ios, tui, core
- evidence: test, journey

spec[mission.acts.agent-asks]
A keep, move, or split requested from inside a session MUST become a decision for the person and MUST NOT take effect before the person answers.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test

spec[mission.move.events-in-order+2]
When a session moves, its entries still waiting in the old mission MUST move with it to the new mission in log order in the same act, and the old mission MUST receive only the notice that the session left.
- status: proposed
- source: decisions/1611-a-move-carries-the-sessions-waiting-entries.md
- applies: core
- evidence: test, model

spec[mission.move.busy]
Vapor MUST refuse to move a session between missions until the old mission has received every earlier event about that session, so that the receiving mission never shows a session that has ended as running. A move refused for this reason MUST change nothing, MUST tell whoever asked for it that it may try again shortly, and MUST leave an approved request from an agent open.
- status: retired
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core, mac, ios, tui
- evidence: test, model
- note: This covers both sides of the rule: the kernel's refusal and what the person, a rule, or a program sees.
- replaced-by: mission.move.carries-entries
- note: Retired because the rule was insufficient: an event the old mission had received but not yet acted on, such as the session's exit, still reached the old mission, and refusing a move for those events too could keep a busy session from ever moving (decision 1611).

spec[mission.move.carries-entries]
A move MUST carry with the child, in log order, every event about it that the old mission has not yet acted on, so that the mission that now holds the child acts on it, and Vapor MUST NOT refuse a move because such events are outstanding. The receiving mission MUST NOT show a session that has ended as running, and the old mission MUST be told only that the child left.
- status: proposed
- source: decisions/1611-a-move-carries-the-sessions-waiting-entries.md
- applies: core, mac, ios, tui
- evidence: test, model

spec[mission.move.old-effects-fail]
A move MUST fail every effect the old mission planned on the session and had not started.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test, model

spec[mission.move.fuel-once]
A move MUST settle the old mission's fuel reservation for the session in the same act that opens the new mission's, so fuel is never held in two missions.
- status: proposed
- source: decisions/1603-keep-move-and-split.md
- applies: core
- evidence: test, model

spec[mission.split.new-parent]
A session that leaves a mission MUST join a new mission in the same act.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

## Row state

Each row of the list shows one word from a closed list of eight (needs you, working, paused, queued, ready, waiting, idle, and ended) and one sentence of at most 80 characters, computed by one function. A row drawn as a session shows exactly what that session's line shows today.

spec[mission.status.one-vocabulary]
Every surface MUST show a mission's state with one word from one closed list and one sentence, computed by one function from the current record of each conversation; an ended row's sentence MUST name its outcome when it is known.
- status: proposed
- source: decisions/1604-one-row-state.md
- applies: core, mac, ios, tui
- evidence: test

spec[mission.needs-you.decisions]
A mission's needs-you count MUST be the number of things waiting on the person in the mission, its sessions, and its child missions: open decisions at the person's stage, and sessions paused for the person with no decision yet; the row MUST show needs you exactly when the count is above zero.
- status: proposed
- source: decisions/1604-one-row-state.md
- applies: core, mac, ios, tui
- evidence: test

## Related sessions

A prompt written as a list can start one mission with a session per item. Its sessions see and prompt each other only by grant.

spec[mission.group.from-list]
A prompt with two to eight list items MUST be offered as one mission with one session per item, split without a model, and shown to the person before it is sent.
- status: proposed
- source: decisions/1605-group-missions.md
- applies: mac, ios, tui, core
- evidence: test

spec[mission.siblings.by-grant]
A session MUST read or prompt another session of its mission only through a grant of that mission, and never a session of another mission without that mission's grant.
- status: proposed
- source: decisions/1605-group-missions.md
- applies: core
- evidence: test

spec[mission.siblings.tell-boundary]
A prompt from one session to another MUST be delivered only at the receiver's turn boundary, labelled as from a session, within the mission's tell limits.
- status: proposed
- source: decisions/1605-group-missions.md
- applies: core
- evidence: test

spec[mission.group.answers-together]
A mission started from several questions MUST show each question with its answer together, and MUST NOT start a combining session unless the person asks or its definition says so.
- status: proposed
- source: decisions/1605-group-missions.md
- applies: mac, ios, tui
- evidence: test, journey

## The list

One list on the CLI, the terminal UI, the Mac, and the phone.

spec[list.one]
Missions and sessions MUST be shown in one list.
- status: accepted
- source: owner 2026-12-09
- applies: mac, ios, tui, core
- evidence: test, journey

spec[list.sections]
The list MUST group kept missions, pinned rows, open rows, and ended rows, and a change of state MUST NOT move a row except when it ends.
- status: proposed
- source: decisions/1606-one-list-with-sections.md
- applies: mac, ios, tui, core
- evidence: test

spec[list.marks-by-mission]
Pins, order, archive, and the person's title MUST be kept per mission subject, read from the session's subject while the mission is shown as that session.
- status: proposed
- source: decisions/1606-one-list-with-sections.md
- applies: core, mac, ios
- evidence: test

spec[list.create-target]
The composer MUST let the person send a prompt as a new session, as a new mission, or into an existing mission.
- status: accepted
- source: owner 2026-12-09
- applies: mac, ios, tui, core
- evidence: test, journey

spec[list.sessions-command.kept]
The `vapor sessions` command MUST keep its output and its JSON shape.
- status: proposed
- source: decisions/1606-one-list-with-sections.md
- applies: core
- evidence: test

spec[list.phone-no-programs]
The phone MUST NOT run, author, or edit a program; it MAY edit settings and rules as data.
- status: accepted
- source: owner 2026-12-09
- applies: ios
- evidence: test

## A stable domain, and sync

A mission's definition and summary reach the person's other devices; its journal is read from its host on demand and is never synced.

spec[mission.domain.prompt-into]
A person MUST be able to start new work in a kept mission by addressing a prompt to it.
- status: accepted
- source: owner 2026-12-09
- applies: core, mac, ios, tui
- evidence: test, journey

spec[mission.summary.derived]
A mission's summary MUST be derived text, kept on its host, synced sealed, and absent when derived text is turned off.
- status: proposed
- source: decisions/1607-mission-summary-and-sync.md
- applies: core
- evidence: test

spec[mission.sync.definition-and-summary+2]
A kept mission's definition and summary MUST sync to the person's other devices, and a mission's journal MUST NOT be synced.
- status: accepted
- source: owner 2026-12-09
- applies: core, mac, ios
- evidence: test
- note: What the person's devices may read on demand is the proposed `mission.journal.on-demand` (decision 1608).

spec[mission.sync.kept-only]
Vapor MUST sync the definition and summary only of kept missions.
- status: accepted
- source: owner 2026-12-09
- applies: core, mac, ios
- evidence: test

spec[mission.offline.edit-later]
A definition change written on another device MUST be applied by the host only when it was sent from the Vapor app, passes the same checks as any other change against what the mission holds, and was based on the current version; otherwise it MUST wait or become a decision for the person.
- status: proposed
- source: decisions/1607-mission-summary-and-sync.md
- applies: core, mac, ios
- evidence: test, model

## Migration

The move to one model happens in stages with no flag day.

spec[mission.migrate.additive]
Each stage of the move to one model MUST only add tables and rows, MUST leave v1 routes, fixtures, and released apps working, and MUST be safe to turn off.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test

spec[mission.migrate.dry-run]
The backfill of implicit missions MUST have a dry run that writes nothing and lists every mapping and anomaly.
- status: proposed
- source: decisions/1600-every-session-in-a-mission.md
- applies: core
- evidence: test
