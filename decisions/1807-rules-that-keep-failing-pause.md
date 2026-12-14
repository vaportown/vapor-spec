# 1807. Rules that keep failing pause

## Status

proposed

## Context

The owner approved trigger hygiene: pause after repeated failure of the same kind, a failure notice at most once an hour, and undelivered events expiring. Steering a running session is never the default. Text from an outside event that reaches a session would let whoever sends the event write into the agent's turn.

## Decision

- A rule pauses after three counted failures in a row with the same reason within seven days, or twelve within an hour. Only failures that show the rule itself is broken count; failures of the work it started, failures caused by the event's content, and a permission mode that was not entered do not.
- Pausing changes no definition. Firings of a paused rule are skipped and recorded, and nothing bursts out at resume. The person is told once and sees the pause wherever the rule is listed.
- A paused rule resumes by the person, or by itself when the observed cause clears. A mission cannot resume its own rule, and approving an unrelated change does not resume it.
- Failure notices come at most once per rule per hour, with counts by reason. The limit is per rule so that one noisy rule does not hide another.
- Only a rule's own firings expire, after its age limit, 24 hours by default (`rule.expire.undelivered`). While a mission is `waiting_fuel` or at `max_parallel`, matching rule firings enter `mission_mailbox` in `state = 'held'` (`mission.mailbox.held-firings`), coalescing by firing key under the rule's overlap policy and expiring by the rule's age limit if still undelivered so ticks accumulated during a spent budget never burst out as a backlog of sessions on refill. Results, Decisions, kernel entries, and commands from the person or a client program never expire.
- Input to a running session waits for the session to be idle by default. Only the person chooses to steer or interrupt, per rule, never over a prompt or a menu, and only through a channel that carries text as data.
- A rule's input names the event by id, kind, and source only. A session reads the event's content, if it wants it, under its own grant.

## Alternatives

- Pausing on any failure count: a malformed event sent on purpose could pause someone's rule.
- Expiring every waiting entry: a result or a person's command would be lost to age.

## Consequences

- The hourly count also pauses a rule, whatever its reasons.
