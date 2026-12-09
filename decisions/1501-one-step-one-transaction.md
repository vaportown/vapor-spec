# 1501. One step is one transaction

## Status

proposed

## Context

A mission's logic must be explainable and must never act twice after a crash. Computing a step can take time (a program, a check), while the store must not be held for long.

## Decision

The daemon takes one mailbox entry, computes the step from the pinned definition outside any transaction (built-in kernel rules, then rules, then the program if there is one, then the manager when nothing else acted), and commits in one short, time-capped transaction that is conditional on the mission's revision: the new state, the consumed entry, one step row, the effect intents, and the results of every effect that lives inside the store. A model is never called inside a step; a model call is an effect whose answer returns as an entry. A step that cannot be computed commits only its record, and after three attempts the mission pauses and asks the person. Vapor bounds effects per step, state size, and steps per minute and per hour.

## Alternatives

- Saving a running interpreter's state and resuming it: binds durable state to one engine's internal format and cannot suspend around calls that must not repeat.
- Computing inside the transaction: holds the store while a program or a check runs.

## Consequences

- A program keeps its place in its state, never in a suspended call.
- A revision mismatch at commit writes nothing and prepares the step again.
