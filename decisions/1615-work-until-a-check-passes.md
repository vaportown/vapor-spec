# 1615. Work until a check passes

## Status

proposed

## Context

The owner approved a built-in definition that works until a check passes, with the check a declared part of the mission, and agreed that its sessions start in the reviewed mode, since in the ask mode it would stop constantly. The owner also approved a "blocked" verdict in a session's own report.

## Decision

- The definition declares its check: a pull request's checks, a session's own report with an optional checking session, or the person's answer. Only the person sets or changes it, and a client program cannot create such a mission.
- Its templates list reviewed, then ask.
- One attempt runs at a time, and none starts while the last start's outcome is unknown.
- A session may report passed, failed, done, or blocked. Blocked asks the person, who may tell the same attempt to continue or count it as failed. A prompt wait or a blocked report is never a failed attempt.
- A passing check, or the deciding session's report that it passed, passes an attempt by itself. Only the person counts as passed an attempt whose check could not be judged, or raises the limit of attempts. Vapor never runs a check command itself; a command check runs in a session under its own mode.

## Alternatives

- Counting a blocked report as a failure: an attempt that needs the person would use up the limit of attempts.
- Running the check command on the host directly: it would run outside any session's permission mode.

## Consequences

- An attempt can wait on the person without being counted, so a mission may stay waiting until the person answers.
