# 0301. Every wake is recorded before Vapor acts on it

## Status

superseded by 1500

## Context

Before this change a mission had one wake condition and refused a signal it was not waiting for. During a session a due interval set one pending flag with no count and no times, and the session's checkpoint could override it. The owner's hourly case asks the manager to judge a late session, which needs to know how many firings arrived and when.

## Decision

Every wake has a key and lands in an inbox before anything acts on it: a trigger firing, a session ending, a session that needs you, fuel returning, a usage limit resetting, a timer, an answer, a stall, or a person's command. A mission accepts wakes at any time. While a run is open, each trigger's wakes fold into one pending wake with a count and the first and last times. A repeated delivery of the same key takes effect once. Every wake ends as a run it opened, a decision that consumed it, or a recorded skip.

## Alternatives

- Queue every firing. An hourly trigger and a long session would build a backlog that nobody wants run.
- Keep the single pending flag. The manager would see that something fired but not how often or how late.
- Let the trigger evaluator hold all pending state. It cannot see wakes that are not triggers, such as a session ending or fuel returning.

## Consequences

"No lost wake" becomes an invariant that a model can check. The inbox is the one place triggers deliver to, and the trigger's firing facts arrive in it unchanged.
