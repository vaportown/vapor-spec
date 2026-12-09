# 1604. One row state and one needs-you count

## Status

proposed

## Context

Each surface computed its own state words and counts, and they could disagree.

## Decision

One function, in the shared core, computes each row's state from the current record of each conversation, each child mission's own row, the mission's status, open Decisions with their stage, starts waiting for a slot, what is due, and an optional outcome. The state is one of eight words, by precedence among rows that have not ended: needs you, working, paused, queued, ready, waiting, idle; ended absorbs a row with nothing pending. The sentence is at most 80 characters of display-safe text, with control and invisible format characters removed, and an ended row names its outcome. The needs-you count is the Decisions at the person's stage about the mission or a current child, plus sessions paused for the person with no Decision yet, plus each child mission's count; the row shows needs you exactly when the count is above zero. Until Decisions are built, the open needs-you notification records with those subjects stand in for them. Every surface reads this count, so the earlier statement that surfaces derive the count from notifications is amended to it.

## Alternatives

- One function per surface: the words drift apart.
- Count notifications only: a paused session with no notification yet would not count.

## Consequences

- The function exists before any surface reads it, with table tests against today's session line.
