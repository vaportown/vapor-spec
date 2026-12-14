# 0300. A run sits above each session start

## Status

superseded by 1500

## Context

Before this change one mission record row was at once the unit of overlap, the unit of fuel reservation, and one session. The owner's cases need a unit that outlives one session: a session paused for fuel and continued the next day, a session followed by a cleanup session, and a manager turn before and after the work.

## Decision

A run holds the mission's one slot from the wake that opens it to the manager's decision that closes it. A run that is paused for fuel, paused at a usage limit, or waiting on needs you stays open. Each session start and manager turn inside a run keeps the existing reserve, claim, start-once, and settle protocol, and carries the id of the session it starts or continues so that its fuel and trail join that session.

## Alternatives

- Keep one level and start a new session after each pause. A pending trigger could then start fresh work ahead of a paused session, and "the paused session continues" would have nothing to continue.
- Replace the mission machine with an event-sourced history. That discards a model-checked protocol and adds replay determinism to maintain.

## Consequences

The existing launch model stays valid, and a second model covers the run with the invariants that at most one run is open and that a paused session goes before any new run. Stored data gains new tables beside the earlier ones, and the earlier wire formats flatten a run to its sessions.
