# 0405. A typed launch plan replaces argument patterns

## Status

proposed

## Context

Today one function emits a launch's flags and another matches the argument list against an allowlist to decide whether the launch is metered for fuel. A flag added in one place and not the other turns fuel metering off for that launch without an error. Print mode, ultra mode, and resuming a native session each need new flags, and several features need to pass client settings in one launch.

## Decision

A typed launch plan is the one source for a launch: mode (interactive or print with a schema), model, effort, ultra mode settings, a native resume that either forks or continues a native session, one merged settings object, and the first prompt. Each client's code renders the plan to a program, arguments, and environment, and metering is decided from the plan, so every launch Vapor builds is metered. Settings from several features merge into one settings argument, and a key set twice with different values fails the plan.

## Alternatives

- **Keep extending the allowlist.** Every new mode repeats the hazard.
- **Pass each feature's settings as its own argument.** On Claude Code a second settings argument replaces the first.

## Consequences

- A refactor of the launch path, done as its own change, with recorded launch lines that keep existing modes byte-identical.
- Sessions a person starts with their own flags keep today's allowlist.
