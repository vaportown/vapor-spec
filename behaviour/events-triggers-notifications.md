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

spec[trigger.definition+2]
A trigger is a rule in a definition: it MUST bind one or more event kinds to one or more effects, with optional conditions and one overlap policy.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test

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

spec[trigger.schedule.once-per-period]
A recurring schedule MUST fire at most once in each of its periods.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model
- critical: yes

spec[trigger.schedule.exact]
When a schedule names an exact time and the machine is awake at that time, the trigger MUST fire at that time.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, budget

spec[trigger.schedule.reason]
When Vapor defers or misses a scheduled firing, it MUST record the reason and show it to the person on request.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core, tui, mac
- evidence: test, journey

spec[trigger.schedule.no-machine-wake]
Vapor MUST NOT wake a sleeping machine to fire a trigger.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test

spec[trigger.schedule.survives-sleep]
When the machine wakes or Vapor restarts, Vapor MUST evaluate every trigger schedule whose time passed in the meantime.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test
- note: This statement covers the schedules of every trigger, including triggers with no mission.

spec[trigger.catch-up.latest]
When several periods of a schedule passed while the host slept or Vapor was stopped, the trigger MUST fire at most once for them unless the person chose otherwise, and the firing MUST report how many were missed.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model

spec[trigger.manual.fire]
A person MUST be able to fire a trigger by hand.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core, tui, mac
- evidence: test

spec[trigger.manual.test]
A person MUST be able to evaluate a trigger against a recorded event without running its actions.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.match.patterns]
A trigger MUST be able to select events by type, by the session, mission, or harness they concern, and by patterns over the event's data, without running code.
- status: proposed
- source: decisions/0211-patterns-not-an-expression-language.md
- applies: core
- evidence: test

spec[trigger.match.check+2]
A rule MAY name a function of its definition's program that decides whether it fires; Vapor MUST run it in the program worker, outside the step's transaction, under the program's deadline and limits.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core, plugins
- evidence: test

spec[trigger.match.unknown-type]
When a trigger names an event type that is neither registered nor a former name, Vapor MUST refuse the trigger and say why.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.match.no-legacy]
A trigger MUST NOT match an event marked legacy unless the trigger names that mark.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.condition.outcomes]
Each condition of a trigger MUST answer allow, defer, or deny, and a deferred firing MUST be evaluated again when the condition can change.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test

spec[trigger.condition.harness]
When a trigger requires a harness with usage left and none has any, Vapor MUST defer the firing until a usage limit resets.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test

spec[trigger.condition.fuel]
While a mission's fuel budget is spent, a wake from that mission's trigger MUST be recorded and held, and the manager MUST be woken with it when the fuel replenishes.
- status: proposed
- source: decisions/0203-loose-schedules-in-the-daemon.md
- applies: core
- evidence: test, model
- note: The manager still makes the decision that `manager.wake.decides-run` gives it, later. The owner states that a paused session continues when fuel replenishes, which is `mission.session.continues`. Holding the wake is a design choice.

spec[trigger.condition.hold]
When a trigger holds a firing for its conditions, Vapor MUST keep the firing pending until the conditions pass or the hold ends, and MUST record which happened.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.flow.debounce]
When a trigger sets a quiet interval, Vapor MUST merge the events that arrive inside it into one firing that reports how many it merged.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.flow.rate]
When a trigger exceeds its rate limit, Vapor MUST merge the excess into the next allowed firing and MUST record that it did.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.flow.stale]
When an event is older than a trigger's age limit at the time Vapor evaluates it, the trigger MUST NOT fire and Vapor MUST record why.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test

spec[trigger.loop.self]
A trigger MUST NOT fire on an event that its own action caused, unless the person allowed it.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test, model

spec[trigger.loop.depth]
Vapor MUST stop a chain of triggers that grows past a fixed length, and MUST report where it stopped.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test, model

## Missions and overlap

spec[trigger.mission.default]
When a mission is created with no trigger, Vapor MUST give it a trigger that fires once a day on a loose schedule.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Open question for the owner: with every session in a mission, this could give every quick prompt a daily trigger. The proposed reading applies it only to a mission created as standing work with no rule. Until the owner rules, this statement stands as written (decision 1600).

spec[trigger.overlap.no-second-session]
While a session of a mission is running, a firing of that mission's trigger MUST NOT start another session.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- critical: yes
- note: Open question for the owner: a kept or group mission may run several sessions at once up to its limit (`limits.parallel.waits`), so a firing could start a session while another runs. Until the owner rules, this statement stands as written (decision 1806).

spec[trigger.overlap.pending-to-manager]
When a session of a mission ends, Vapor MUST wake the manager and tell it how many firings arrived while the run was open, and when.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- note: Open question for the owner: with missions as actors, pending firings are mailbox entries, and this statement applies only to a mission that has a manager (`manager.mission.every`). Until the owner rules, this statement stands as written (decision 1600).

spec[trigger.overlap.policy]
Each trigger MUST have one overlap policy that says what a firing does while the trigger's target is busy, and the policy MUST be to merge into one pending firing unless the person chose another.
- status: proposed
- source: decisions/0212-overlap-defaults-to-coalesce.md
- applies: core
- evidence: test

spec[trigger.mission.inbox-once+2]
Vapor MUST deliver each firing of a mission's rule to that mission's mailbox exactly once.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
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
- note: With missions as actors, the wake is the entry the firing puts in the mission's mailbox (decision 1800).

spec[trigger.owner.required+2]
Every enabled rule MUST belong to the owner of its definition: the person, a mission, a plugin, or Vapor itself.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test

spec[trigger.owner.person-controls]
A person MUST be able to list, disable, and remove any trigger that is not built in.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core, tui, mac
- evidence: test

spec[trigger.owner.from-token]
Vapor MUST take a trigger's owner from the token that wrote it, and never from a value the caller supplies.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

## Firing and actions

spec[trigger.action.chain]
A trigger MAY name a chain of actions, and Vapor MUST run them in order.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[trigger.action.chain-stops]
When an action in a trigger's chain fails, Vapor MUST NOT run the actions after it.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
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

spec[trigger.fire.unknown-reported]
If Vapor cannot tell whether an action ran, it MUST tell the person.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core
- evidence: test

spec[trigger.fire.unknown-no-repeat]
If Vapor cannot tell whether an action ran, it MUST NOT run the action again unless the trigger marks it safe to repeat.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core
- evidence: test

spec[trigger.inspect.why]
For each trigger, Vapor MUST show its recent firings, the firings it suppressed or deferred, and the reason for each.
- status: proposed
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- applies: core, tui, mac
- evidence: test, journey

spec[trigger.action.kinds+2]
A rule MUST be able to start a session, open a notification or a Decision, and answer a Decision within the safe scope for automatic answers; a rule in the global definition MUST also be able to run a command and send an event to a mission.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core, plugins
- evidence: test

## Trigger safety

spec[trigger.owner.agent-scope+2]
A rule written by a session MUST be in its own mission's definition, and MUST receive only events about that mission, its sessions, and its scoped records, unless the person granted more.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.owner.agent-limits]
A trigger written with the token of a session in a mission MUST carry an expiry and a limit on how often it fires.
- status: proposed
- source: decisions/0210-triggers-are-stored-records.md
- applies: core
- evidence: test
- note: The limits are the rule's rate, an end condition that the kernel caps, and `evolve.agent-rules-bounded` for effects that reach outside Vapor (decision 1800).

spec[trigger.write.token]
Vapor MUST refuse a request that creates, changes, or fires a trigger unless it carries a token that Vapor issued.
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

spec[trigger.webhook.proof-limit]
When requests to a webhook listener fail their proof more often than its limit allows, Vapor MUST refuse further requests to that listener until the limit's interval ends, and MUST tell the person.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test

spec[trigger.webhook.page-guard]
A webhook listener on the machine MUST refuse a request sent by a web page.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test
- critical: yes

spec[trigger.webhook.replay]
A webhook listener MUST refuse a signed request whose signed time is outside the allowed interval.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test

spec[trigger.webhook.duplicate]
A webhook listener MUST treat a request with a delivery id it has already received as received, and MUST NOT record a second event for it.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test

spec[trigger.webhook.store-before-ack]
A webhook listener MUST answer success only after the request's event is durably recorded.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core, web
- evidence: test
- critical: yes

spec[trigger.webhook.overload]
If a webhook listener cannot store a request, it MUST refuse the request with an error, and it MUST NOT discard a request it has accepted.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core, web
- evidence: test

spec[trigger.webhook.secret]
Vapor MUST keep a webhook listener's secret in the operating system's secret store and MUST NOT write it to an event, a trigger, or a diagnostic file.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core
- evidence: test

spec[trigger.webhook.relay-holds]
When a person enables an internet address for a webhook listener, the relay MUST hold each accepted request while the machine is unreachable and deliver it when the machine reconnects.
- status: proposed
- source: decisions/0204-webhooks-loopback-then-relay.md
- applies: core, web
- evidence: test, journey

spec[trigger.webhook.relay-verify]
The machine MUST verify the signature of each request that the relay delivers.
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

spec[notification.count.same-everywhere+3]
Every surface MUST show the needs-you count that one function computes from the Decisions waiting at the person's stage and the sessions paused for the person with no Decision yet, never counting passive needs-you notifications, so that all surfaces show the same count.
- status: proposed
- source: decisions/1604-one-row-state.md
- applies: core, tui, mac, ios
- evidence: test, journey
- note: Until Decisions are built, the Decisions part is the open needs-you notification records with the same subjects (decision 1604).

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

spec[notification.mission.wakes-manager+3]
When a session in a mission needs you through a request its client declared, Vapor MUST put the request in the mission's mailbox, where the mission's handlers, its manager among them, see it.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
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

spec[notification.answer.plugin-action+2]
When a Decision names a plugin's declared action as its answer path, Vapor MUST deliver the answer by invoking that action.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
- applies: core, plugins, forum
- evidence: test

spec[notification.answer.not-agent]
Vapor MUST refuse an answer to a notification that is sent with a session's token.
- status: proposed
- source: decisions/0205-local-requests-need-a-token-and-no-page.md
- applies: core
- evidence: test
- critical: yes

## Needs you as a Decision

With missions as actors, each thing that needs a person is one Decision, and a needs-you notification delivers it.

spec[notification.needs-you.decision]
Each thing that needs a person MUST be one Decision, and its needs-you notification MUST be the delivery of that Decision.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
- applies: core
- evidence: test
