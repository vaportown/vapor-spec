# 0211. Trigger filters are patterns, with a check program for the rest

## Status

proposed

## Context

Filters must cover most cases and stay safe to evaluate on every event.

## Decision

A trigger filters events by type, by equality on envelope fields, and by JSON patterns over the event's data. A sandboxed `check` program covers the rest.

## Alternatives

- CEL or a JavaScript predicate. Either covers more in one place, and costs an embedded evaluator on the hot path, a new language for people and agents, and a wider attack surface. A plugin condition can add either later without a change to stored triggers.

## Consequences

Some filters need a `check` and pay a process start. The pattern form is data, so a trigger editor and an agent can build it from the type's schema.
