# 0201. Append guarantee by family

## Status

proposed

## Context

The log promises that an event and the change it reports go together. Only part of the daemon's state lives in its SQLite store. Harness, lease, and usage state is a snapshot written to a JSON state file by temporary file and rename. The session table lives in memory and is flushed to SQLite on its own schedule. The trail store is its own database, and Vapor Browser keeps its own table. Today's broadcast runs after the in-memory change.

## Decision

Each event family carries one of four guarantees, recorded in the registry:

- `atomic` for state in the daemon's store (missions, the mission fuel ledger, Forum's records, triggers, schedules, webhooks, notifications): the event is written in the transaction of the change.
- `keyed` for state in another store (trails, routing decisions, Vapor Browser handoffs): the producer commits first, then appends with an id derived from the change, and at start it sends again what the log lacks. The unique source and id drop the repeats.
- `after` for state outside SQLite (the pool file, the in-memory session table, plugin folders): the event is appended after the change and before any reader hears of it. At start the daemon compares the loaded state with the latest state event for each harness and session, and appends one correcting event for each difference.
- `observed` for facts with no stored state, such as sleep, wake, and power: the event records what the daemon saw.

## Alternatives

- Move the pool state and the session table into the daemon's store first. It is a migration of live harness state with its own dry run and recovery plan, the pool file stays frozen for released hosts, and triggers gain nothing a person can see from it.
- Claim the `atomic` guarantee for every family. It is false for half of them.
- Attach the trail database to the same transaction. SQLite does not keep a transaction across attached files atomic in WAL mode after a crash.

## Consequences

A trigger on harness or session events may, after a crash, see one correcting event instead of the exact sequence. A later move of the pool state into the daemon's store upgrades two families to `atomic` without changing any reader. Each slice that adds an `atomic` family writes its events in its own transactions from the first day.
