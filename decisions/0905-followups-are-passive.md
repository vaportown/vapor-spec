# 0905. Side notes are passive needs-you records

## Status

proposed

## Context

The owner asked that the needs-you list include side notes an agent leaves that the person could follow up, such as a docs page that also looks out of date. The glossary defines needs you as something that cannot continue until a person acts, and nothing waits on a side note.

## Decision

A side note becomes a needs-you notification with need `followup` and passive urgency. It is listed with the person's other needs-you items, and it is never counted in the badge and never pushed to a device.

A side note stays open across turns until the person dismisses it, sends it to the session as a prompt, or archives the session. A session keeps at most ten open side notes, and an eleventh resolves the oldest.

## Alternatives

- File side notes as `report` notifications. They would leave the needs-you list the owner asked them to join.
- Count them like questions. The badge would grow for things that nothing waits on.

## Consequences

- The badge count and the needs-you count exclude passive records.
- The glossary entry for needs you gains a note that passive side notes are listed and not counted.
