# 1502. The journal sits beside state, apart from the event log

## Status

proposed

## Context

The event log already records facts with cursors and carries no prompt text. A mission also needs the text of what it did and why, kept longer.

## Decision

Two streams joined by cause. The journal is a step table and an effect table beside the mission's state on its host. No step reads it to decide; recovery reads it to settle effects, and people and agents read it to learn why. It is bounded by retention rules (`journal.retention+2`: compacting aged resolved rows while keeping every unresolved unknown effect until it is resolved or the mission is deleted, and retaining at least the last `N` committed program steps alongside the latest snapshot so engine cutover replay has deterministic step history). When a mission starts, pauses, continues, or ends, Vapor emits a lifecycle event in the same transaction; lifecycle events carry ids, reasons, and counts only, and never carry text that a manager or a session wrote. Text that a manager writes stays out of trails and never leaves the host running the mission except to a device signed in by the person.

## Alternatives

- One stream: either the log would carry prompt text, or the journal would lose its reasons, and every publish would pay for effect rows.
- Storing manager text in a trail: skipped wakes and mission steps have no session conversation.

## Consequences

- Explaining a mission joins the two streams.
- The journal stays on the host that runs the mission; the person's own devices fetch it on demand.
- Decision 0305 is superseded by this record.
