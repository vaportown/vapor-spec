# 1601. Membership is a table of stays

## Status

proposed

## Context

A session needs a parent that can change, and released apps sync and decode the session record, so it cannot gain a field.

## Decision

Membership is an append-only table of stays, each one session record in one mission over a range of the event log, beside the current parent on the mission's own child row. Each event about a session is attributed to the mission it belonged to when the event was recorded. All the records that continue one conversation belong to the same mission, and keep, move, and split act on them together. Membership is never read from the form of a session's id, and never written into the earlier session record or its facets.

## Alternatives

- A field on the session record: shows on released apps' wire.
- The session id's prefix: cannot change parent.
- A list of children on the mission alone: a session would sit in two lists during a move.

## Consequences

- One join per list read, and a visible history of every move.
