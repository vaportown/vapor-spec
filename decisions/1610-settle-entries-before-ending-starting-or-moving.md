# 1610. Settle entries before ending, starting again, or moving

## Status

proposed

## Context

A simulation of the mission kernel found orders of events that the earlier rules allowed and that left a mission wrong: entries about sessions that had already ended outlived the mission, an ephemeral mission ended while an entry about its session still waited, a second start began before the first one had reported, a Decision opened after a mission's end could not be answered, and a session moved before its old mission had seen its earlier events, so the receiving mission showed a session that had ended as running. Some readers also took the revision to rise by exactly one per step.

## Decision

- When a mission ends, waiting entries about its sessions that already ended are dropped in the end's transaction, with the end as the recorded reason. None of them is passed to the root supervisor.
- An ephemeral mission ends only when its last session has ended or left and no entry about its sessions still waits.
- A session child has at most one start in flight, from planning until the session reports, and the session's own report settles the start.
- An answer still takes effect only while its Decision is open, and ending a mission withdraws its open Decisions. A Decision about an uncertain outcome that is opened after its mission ended is answered only by the person, only records the outcome, and offers no retry.
- A move waits until the old mission has received every earlier event about the session. A move that comes too early changes nothing, and whoever asked for it is told to try again shortly: the person sees a message, and a rule or a program gets a failure it may retry at its next step, and an approved request from an agent stays open. The receiving mission never shows a session that has ended as running.
- A mission's revision never falls and rises in every transaction that changes what a step reads. It may rise by more than one.

## Alternatives

- Passing late entries to the root supervisor: root would hold work about sessions that no mission owns.
- Queueing an early move until it can apply: the person would see a move that has not happened, and a rule could not tell whether it applied.
- Two statements for the early move, one for the kernel and one for what the person sees: they would say the same rule twice.

## Consequences

- The formal models check the end, the single start, the after-end question, and the move order.
- The move flows in the apps, and agent requests that move a session, can no longer assume a move applies at once.
