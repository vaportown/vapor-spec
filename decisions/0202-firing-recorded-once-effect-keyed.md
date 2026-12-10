# 0202. A firing is recorded once and its effect is keyed

## Status

proposed

## Context

A crash between "the trigger fired" and "the session started" must produce neither zero sessions nor two. A mission also wakes for things that are not firings, such as a session ending, fuel returning, or an answer, and the mission keeps one wake inbox for all of them. People ask why something ran, or why it did not.

## Decision

The trigger evaluator reads the log after its cursor, inserts each firing under a unique key, and advances the cursor in one transaction. The key is the event's position for an event source, the period for a schedule, the group and window for a merged burst, and the caller's id for a manual fire. Every action carries the firing id as its idempotency key. Daemon actions (start a session, wake a mission, open a notification) refuse a repeated key. An outside command receives the key, and after a crash it runs again only when the trigger marks it safe to repeat; otherwise the firing becomes `unknown` and the person is told.

When a scan fails, the daemon schedules another scan. It increases the wait up to one minute and enforces a short delay even when new events arrive. Before retrying an action, it checks the stored firing and any keyed session record. If an action may already have run and its outcome stays uncertain, the daemon records that uncertainty. If the store keeps refusing a firing for another reason, the daemon records a failure once it can write again.

For a mission's trigger, the evaluator delivers each firing once to the mission's wake inbox, keyed by the firing key, and does not hold it back. The inbox applies the trigger's overlap policy while a run is open. For a trigger with no mission, the evaluator applies the policy itself.

Every firing, suppressed firing, and deferral is stored with its reason, and `vapor trigger why` reads them.

## Alternatives

- At-most-once delivery, advancing the cursor first. A crash loses firings.
- At-least-once delivery with no key. A crash starts duplicate sessions.
- The evaluator holds pending firings for missions too. Two places then hold pending state for one mission, and wakes that are not firings have no home.
- The mission inbox holds pending state for every trigger. A trigger with no mission has no inbox.

## Consequences

Outside commands can end in an `unknown` state that a person resolves. A TLA+ model of the evaluator proves at most one firing per trigger and key, at most one start per period, and exactly one inbox delivery per firing of a mission's trigger. The mission model proves that no delivered wake is lost.
