# 1607. A kept mission's summary, and its sync

## Status

proposed

## Context

A kept mission is a stable domain the person may open from any device. The owner chose that its definition and summary sync and its journal stays on its host.

## Decision

A host-side writer keeps each kept mission's summary: counts and states update when a turn ends, and the text is rewritten on the mission's summary schedule. The summary is derived text, kept on its host, synced sealed, and absent when derived text is turned off. A definition change written on another device applies only when it was sent from the Vapor app, passes the same checks as any change against what the mission holds, and was based on the current version; otherwise it waits or becomes a Decision for the person.

## Alternatives

- Refresh the summary by rules in the built-in definitions: every kept mission would count as waking itself and need a manager.
- Apply remote edits as the person's own: an unsigned or stale edit could widen the mission.

## Consequences

- A domain can be read and edited from another device while its host is off, and nothing unchecked applies.
