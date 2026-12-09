# 1503. Effects are recorded before and after, and an unknown is never repeated

## Status

proposed

## Context

A restart must never repeat an effect that may already have happened outside Vapor, and must never leave one silently undone.

## Decision

Each effect's intent is recorded before it touches anything outside the step's transaction, and it settles as ok, failed, or unknown. An executor writes failed from an observation only while it also makes the queued request impossible to carry out; otherwise the result is unknown. While an effect is unknown, a new effect of the same command on the same subject from the same mission is refused; for a command that is not repeat-safe, only the person can answer that it did not happen or should be retried. Effect keys are positional (claim number, step, index), so a re-run of a crashed step reproduces them, and a key already recorded is never carried out again. A model call's inputs and answer are stored with its row, so it is never sent twice for one step.

## Alternatives

- A hash of the arguments as the key: two intended identical effects would collide.
- A random key: a re-run would mint a new one and repeat the effect.
- Recording an interrupted model call as unknown: correct in form, but it asks the person about a call with no outside effect; an interrupted tool-free model call is recorded failed.

## Consequences

- Correctness of keys rests on step determinism, which the handlers keep and recovery checks.
- A crash during a manager turn costs that turn's fuel.
