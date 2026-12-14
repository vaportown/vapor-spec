# 1504. One typed vocabulary of commands

## Status

proposed

## Context

The CLI, the terminal UI, the apps, rules, programs, and the manager each had their own way to ask Vapor to act.

## Decision

Every command comes from one typed, versioned vocabulary with arguments, the grant it needs, its class, whether it is repeat-safe, and closed failure reasons. A command from a person or an agent becomes a mailbox entry that the next step turns into an effect, so it is journaled with its writer. `timer.set@1` arms a one-shot timer only; recurring schedules live exclusively on declarative `MissionSchedule` entries in definitions. A definition names its vocabulary version. A definition refers to values of the event or the state only by path and never holds an expression, and text from an event or a mission's state never goes into a prompt or a question.

## Alternatives

- Route handlers that act directly: a second path with its own idempotency and no journal row.
- Text placeholders and operators in definitions: the first step of an expression language, and a way to put event text into prompts.

## Consequences

- A person's command waits for the mission's current step; control commands jump the queue.
