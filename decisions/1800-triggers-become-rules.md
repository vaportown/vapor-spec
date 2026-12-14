# 1800. Triggers become rules in definitions

## Status

proposed

## Context

Triggers and mission wakes were two lists of what reacts to what, with two journals.

## Decision

A standalone trigger is a rule in the host's global definition, run by the root actor; a mission's trigger is a rule in its definition. Declarative patterns (`trigger.match.patterns`), the overlap policy, loop guards, firing keys, and the owner taken from the token carry over, and actions become effects; rules never invoke a program worker function at match time (`trigger.match.check` is retired). A rule that runs a host command is a command rule: it lives only in the global definition and stays on the trigger evaluator, confined as today, because running a host command is outside a pure step. A rule written by a session lives in its own mission's definition and receives only events about that mission unless the person granted more. The trigger commands and routes keep their shapes, and stored triggers stay readable by the version they replaced for one release.

## Alternatives

- Keep triggers as their own records beside definitions: two lists and two journals.
- Put running a command into the vocabulary of steps: crosses the boundary of a pure step.

## Consequences

- The trigger statements read "rule" where they read "trigger", and keep their ids.
