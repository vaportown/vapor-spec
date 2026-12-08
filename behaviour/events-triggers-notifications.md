# Events, triggers, and notifications

Vapor records everything that happens on a host as events in one durable log, and triggers turn those events into actions such as waking a mission's manager. A notification is one record that reaches every surface and every trigger, and "needs you" is the kind that waits for a person.

The owner asks to "focus mostly on the trigger design and capability in implementing the first version", and to consider how triggers fit with missions and plugins.

## Events

spec[event.log.single]
Vapor MUST record everything that happens on a host as events in one durable log, each in the same envelope.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core
- evidence: test

spec[event.log.atomic]
When Vapor changes state that it keeps in the daemon's own store, it MUST record the change and its event in one transaction.
- status: proposed
- source: decisions/0201-append-guarantee-by-family.md
- applies: core, forum
- evidence: test
- critical: yes

spec[event.log.keyed]
When a component of Vapor changes state that it keeps outside the daemon's own store, Vapor MUST record the change's event after the change is saved and MUST NOT lose that event across a restart.
- status: proposed
- source: decisions/0201-append-guarantee-by-family.md
- applies: core, trail, browser
- evidence: test

spec[event.log.reconcile]
When Vapor starts, it MUST record a correcting event for each harness and each session whose loaded state differs from the last event recorded for it.
- status: proposed
- source: decisions/0201-append-guarantee-by-family.md
- applies: core
- evidence: test

spec[event.log.order]
Vapor MUST give each event a position in the log, and a reader MUST receive events in position order.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core
- evidence: test

spec[event.cursor.resume]
When a reader presents a position, Vapor MUST deliver every retained event after that position, in order, and then continue with new events.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core, tui, mac
- evidence: test

spec[event.envelope.identity]
When an event arrives with the source and id of an event already recorded, Vapor MUST NOT record it again.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core
- evidence: test, model

spec[event.trust.legacy]
Vapor MUST mark an event that arrives through the released event route of version 1 as legacy.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

spec[event.envelope.subject]
An event MUST name what it is about in the reference form `<kind>/<id>`.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core, forum
- evidence: test
- note: Forum references and internal links in rendered sessions use the same form.

spec[event.type.registered]
Vapor MUST refuse an event whose type is not built in or declared by an installed plugin.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core, plugins
- evidence: test

spec[event.type.reserved]
Outside a family granted to it, a plugin or a local program MUST NOT be able to record an event of a built-in type with any trust mark other than legacy.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[event.content.no-prompt-text]
An event of a built-in type MUST NOT contain prompt text or model output.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core, trail
- evidence: test
- critical: yes

spec[event.retention.keeps-open-work]
Vapor MUST NOT remove an event that an unfinished firing or an open notification refers to.
- status: proposed
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- applies: core
- evidence: test

spec[event.compat.released-readers]
Programs and plugins built for a released version MUST keep receiving events in the formats that version defined.
- status: proposed
- source: decisions/0209-released-readers-keep-todays-broadcast.md
- applies: core, mac, ios, web, plugins
- evidence: test
- critical: yes

## Trigger sources and schedules

spec[trigger.lifecycle.built-in]
Vapor MUST provide its own lifecycle events, such as those of sessions, missions, harnesses, and notifications, and the lifecycle events of trails as built-in trigger sources.
- status: accepted
- source: owner 2026-12-07
- applies: core, trail
- evidence: test
- note: Owner: "built-in triggers for vapor/trail lifecycle events."

spec[trigger.webhook.local]
A person MUST be able to create a webhook listener on the host whose accepted requests become events that triggers can match.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test, journey
- note: Owner: "ideally we can enable local webhook listeners". The owner hedged, so the MUST waits on the owner.

spec[trigger.schedule.recurring]
A trigger MUST be able to fire on a recurring schedule.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[trigger.schedule.loose-default]
When a recurring schedule names no exact time, Vapor MUST choose the moment inside each period at which the trigger fires.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model

spec[trigger.catch-up.latest]
When several periods of a schedule passed while the host slept or Vapor was stopped, the trigger MUST fire at most once for them unless the person chose otherwise, and the firing MUST report how many were missed.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model

spec[trigger.condition.fuel]
While a mission's fuel budget is spent, a wake from that mission's trigger MUST be recorded and held, and the manager MUST be woken with it when the fuel replenishes.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model
- note: The manager still makes the decision that `manager.wake.decides-run` gives it, later. The owner states that a paused session continues when fuel replenishes, which is `mission.session.continues`. Holding the wake is a design choice.

## Missions and overlap

spec[trigger.mission.default]
When a mission is created with no trigger, Vapor MUST give it a trigger that fires once a day on a loose schedule.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[trigger.overlap.no-second-session]
While a session of a mission is running, a firing of that mission's trigger MUST NOT start another session.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- critical: yes

spec[trigger.overlap.pending-to-manager]
When a session of a mission ends, Vapor MUST wake the manager and tell it how many firings arrived while the run was open, and when.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model

spec[trigger.mission.inbox-once]
Vapor MUST deliver each firing of a mission's trigger to that mission exactly once, as a recorded wake.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core
- evidence: test, model
- critical: yes

spec[trigger.mission.wake]
When a mission's trigger fires, the wake MUST name the trigger, the period, how late the firing is, and how many periods were missed.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model
- note: A mission converted from the earlier version meets this only after a person gives it a manager.

## Firing and actions

spec[trigger.action.chain]
A trigger MAY name a chain of actions, and Vapor MUST run them in order.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[trigger.fire.once]
Each matching event and each schedule period MUST produce at most one firing of a trigger, including when Vapor stops and restarts in between.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core
- evidence: test, model
- critical: yes

spec[trigger.fire.effect-once]
When an action starts a session, wakes a mission, or opens a notification, Vapor MUST apply it at most once for each firing.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core
- evidence: test, model
- critical: yes

spec[trigger.inspect.why]
For each trigger, Vapor MUST show its recent firings, the firings it suppressed or deferred, and the reason for each.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core, tui, mac
- evidence: test, journey

## Trigger safety

spec[trigger.owner.agent-scope]
A trigger written with the token of a session in a mission MUST be able to wake only that mission.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.write.page-guard]
A web page MUST NOT be able to create, change, or fire a trigger.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.external.no-authority]
An event MUST NOT grant any permission: a trigger's action runs with what the person the trigger belongs to may do, whatever the event contains.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[trigger.external.payload-opt-in]
Content received from outside the host MUST reach an agent only when the trigger asks for it, and MUST be marked as outside content.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.webhook.proof]
A webhook listener MUST refuse a request that carries neither the listener's token nor a valid signature for it.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.webhook.relay-blind]
The relay MUST NOT hold a webhook listener's signing secret or be able to read a stored request body.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: web
- evidence: test
- critical: yes

## Notifications

spec[notification.system.single]
When Vapor tells a person about something outside the screen or command they are using, or asks them to act, it MUST do so through a notification in one notification system.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, browser
- evidence: test

spec[notification.reach.interfaces-and-triggers]
A notification MUST reach Vapor's surfaces and MUST be available to triggers as events.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey

spec[notification.report.declared]
An agent or a manager MUST be able to open a report or a problem notification through a command available inside its session.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core
- evidence: test

spec[notification.count.same-everywhere]
Every surface MUST derive its needs-you count from the open notifications, so that all surfaces show the same count.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, tui, mac, ios
- evidence: test, journey

spec[notification.push.no-agent-text]
A delivery to a phone MUST NOT contain text written by an agent unless the person turned that on.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, web, ios
- evidence: test
- critical: yes

## Needs you

spec[notification.needs-you.detected]
Vapor MUST detect that a session needs you from what the session's client and terminal report.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey

spec[notification.needs-you.declared]
An agent MUST be able to declare that it needs you through a command available inside its session.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey

spec[notification.needs-you.question]
A declared need MAY carry a question and the possible answers.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core
- evidence: test

spec[notification.needs-you.through-triggers]
Every change in whether something needs you MUST be an event that a trigger can match.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Owner: "triggers should also be how we model 'needs you'". Decision 0206 makes the notification the record and models every interruption as a built-in trigger: `notification.interrupt.built-in-trigger`. Whether that meets the owner's intent waits on the owner.

spec[notification.interrupt.built-in-trigger]
Every interruption that Vapor makes for a notification, including telling a mission's manager, MUST be the action of a built-in trigger that a person can list, disable, and copy.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, tui, mac
- evidence: test

spec[notification.inbox.always]
While a needs-you notification is open, every surface MUST list it, whatever the delivery rules say.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, tui, mac, ios
- evidence: test, journey
- critical: yes

spec[notification.mission.wakes-manager]
When a session in a mission needs you, Vapor MUST tell the mission's manager.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core
- evidence: test
- note: A mission converted from the earlier version meets this only after a person gives it a manager.

spec[notification.browser.private]
A notification for a private browser tab MUST NOT contain the request's message or anything that identifies the page or the sign-in it uses.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: browser, core
- evidence: test
- critical: yes

## Answers

spec[notification.answer.reaches-asker]
When a person answers a needs-you notification on any surface, Vapor MUST deliver the answer to the session, mission, or program that asked.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, tui, mac, ios
- evidence: test, journey

spec[notification.answer.first-wins]
When two answers arrive for one notification, Vapor MUST apply the first and MUST tell the sender of the second which answer was applied.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core
- evidence: test, model
- critical: yes

spec[notification.answer.seen-version]
When an answer states which version of a notification the person saw and the notification changed after that version, Vapor MUST refuse the answer and return the current notification.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[notification.answer.plugin-action]
When a needs-you notification names a plugin's declared action as its answer path, Vapor MUST deliver the answer by invoking that action.
- status: proposed
- source: decisions/0206-notification-is-the-record.md
- applies: core, plugins, forum
- evidence: test

spec[notification.answer.not-agent]
Vapor MUST refuse an answer to a notification that is sent with a session's token.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes
