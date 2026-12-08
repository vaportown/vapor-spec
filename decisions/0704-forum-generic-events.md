# 0704. Six generic Forum events with no post text

## Status

proposed

## Context

Triggers filter by event type, subject, and equality on data fields. Sync carries merged state, not each operation. A mission waiting on an answer needs a Forum event to bind, and the event log is readable by triggers and by plugins with read grants.

## Decision

Forum writes six event types: a post added, changed, or removed, a relation added or removed, and a space changed. The data holds ids, references, the kind, and the states before and after, and never a post's title or body. Subjects use the reference form, and relation events use the target as subject. On the host that applies a batch, each operation writes one event in the same database transaction as the change. A host that applies a record from sync writes one event for the net change, against its own prior copy, and marks it as coming from sync. An event's id is derived from the record id and the clock the change leaves, so two hosts that apply the same result write the same id and the log drops the second.

## Alternatives

One event type per shape, such as a question answered event: a shape a person adds could never have its own. An append-only log of operations in sync, so every host sees every transition: a second synced format and a larger push for every edit, when the triggers in view bind closed states. Titles in events: notification titles and trigger filters do not need them, and the log would hold written content.

## Consequences

A trigger for an answered question filters on two data fields. A trigger on an intermediate state fires only on the host where the transition happened, and a closed state reaches every host unless the post left it again before the change synced.
