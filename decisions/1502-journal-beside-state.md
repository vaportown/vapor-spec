# 1502. The journal sits beside state, apart from the event log

## Status

proposed

## Context

The event log already records facts with cursors and carries no prompt text. A mission also needs the text of what it did and why, kept longer.

## Decision

Two streams joined by cause. The journal is a step table and an effect table beside the mission's state on its host. No step reads it to decide; recovery reads it to settle effects, and people and agents read it to learn why. It is bounded by retention rules and keeps every unresolved unknown effect until it is resolved or the mission is deleted. Lifecycle events still go to the log, with ids only.

## Alternatives

- One stream: either the log would carry prompt text, or the journal would lose its reasons, and every publish would pay for effect rows.

## Consequences

- Explaining a mission joins the two streams.
- The journal stays on the host that runs the mission; the person's own devices fetch it on demand.
