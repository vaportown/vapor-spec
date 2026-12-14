# 0211. Trigger filters are declarative patterns

## Status

proposed

## Context

Filters must cover rule matching without running untrusted or out-of-process code on every event.

## Decision

A trigger (rule) filters events declaratively by type, by equality on envelope fields, and by JSON patterns over the event's data (`trigger.match.patterns`). No program or worker predicate runs at rule match time (`trigger.match.check` is retired); stateful program decisions happen inside a mission's `step(state, entry, context)` handler (decision 1701), and check-driven retries use `until-check` definitions (decision 1615).

## Alternatives

- Running a sandboxed `check` program or JS worker function on rule matching. It pays IPC and worker overhead on event fan-out and duplicates `step(state, entry, context)`.
- CEL or an embedded expression predicate. It adds an expression language on the hot path and widens the definition surface.

## Consequences

The pattern form is pure data, so the daemon evaluates every rule match in memory with zero worker calls, and editors and agents can build filters directly from the event type's schema.
