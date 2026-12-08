# 0200. One event log in the daemon's store

## Status

proposed

## Context

The daemon broadcasts a closed set of pool events to a WebSocket and to plugin processes in one step, with no replay: a reader that falls behind receives a fresh snapshot instead of what it missed. Missions keep their own wake list, the Mac app and the cloud each decide what to announce from fixed lists, and Vapor Browser keeps a second "needs you" system. Triggers need one place where every fact about a machine is recorded once, in order, and can be read again after a crash, a sleep, or a slow reader.

## Decision

Vapor keeps one append-only event table in the daemon's SQLite store. Every event has the same envelope: a position in the log, a source, an id unique within that source, a registered type, the times it happened and was recorded, a subject written `<kind>/<id>`, indexed references to the session, mission, harness, and project, the event that caused it, a trust mark set by the daemon, and a small data object validated against the type's schema. Readers hold a cursor and page or stream from it. A second event with a known source and id is acknowledged and not recorded again.

One registry lists every built-in type, and each producing component emits under its reserved family. Built-in types hold ids, counts, states, and times, never prompt text or model output. A plugin's own types are `ext.<plugin-id>.<name>`.

## Alternatives

- A separate log file or a second database. It loses the shared transaction with state in the daemon's store, which is the basis of recording a firing once.
- An in-memory bus with a durable outbox per consumer. It repeats today's design with more tables, and each consumer reinvents replay.
- An embedded message broker. It adds a dependency for a single-writer, single-host workload.

## Consequences

Each state change costs one more row. High-rate state reports are compacted to the latest per subject after an hour. Retention prunes by age and row count, keeps events that an unfinished firing or an open notification refers to, and tells a reader whose cursor is older than the oldest row that a gap exists. The log is local to one host, so a view across hosts reads each host. Any component that adds an event type adds it to the one registry. Forum's references and the internal links in rendered sessions share the subject's `<kind>/<id>` form.
