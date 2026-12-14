# 1607. A kept mission's summary, and its sync

## Status

proposed

## Context

A kept mission is a stable domain the person may open from any device. Its definition and summary sync, and its journal is not synced.

## Decision

A host-side writer keeps each kept mission's summary: counts and states update when a turn ends, and the text is rewritten on the mission's summary schedule. The summary is derived text, kept on its host, synced sealed, and absent when derived text is turned off. Only kept missions sync their definition and summary; ephemeral missions under the built-in ephemeral definition with no rules or program of their own stay local and are exempt from global and project `fuel.budgets` caps unless opted into a governed mission definition (decision 1608). A definition change written on another device applies only when it was sent from the Vapor app, passes the same checks as any change against what the mission holds, and was based on the current version; otherwise it waits or becomes a Decision for the person.

## Alternatives

- Refresh the summary by rules in the built-in definitions: every kept mission would count as waking itself and need a manager.
- Apply remote edits as the person's own: an unsigned or stale edit could widen the mission.

## Consequences

- A domain can be read and edited from another device while its host is off, and nothing unchecked applies.
