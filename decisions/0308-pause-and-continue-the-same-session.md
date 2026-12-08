# 0308. A paused session continues as the same session

## Status

proposed

## Context

The owner writes that "when fuel replenishes ... the paused session continues". Before this change a mission that ran out of fuel started a new session later from its checkpoint. A session that reaches a usage limit with no harness to move to held in its terminal, and one client can also continue by itself after its limit resets.

## Decision

A session paused for fuel or at a usage limit keeps its identity and trail, and its run stays open. Vapor continues it in the client's own conversation when the original harness is ready and its context is small, and otherwise switches it to another harness with the trail's recap. The continuation goes before any new run, and a grant of fuel continues it at once. In a mission, a session with no harness to move to pauses until the earliest reset instead of entering needs you, because no person has to act, and Vapor turns off the client's own continue-at-limit so that only one side resumes. When a mission both needs you and is paused for fuel, every surface shows needs you.

## Alternatives

- Always start fresh from the session's report. It is cheap, loses work in progress, and is not what the owner wrote.
- Always resume in the client's own conversation. A long conversation resumed cold re-reads its whole context at full price, and some harnesses cannot resume.
- Keep the process alive and paused. It holds a harness and a terminal pane for a day.
- Put a session with no harness left in needs you, as outside a mission. It would wake a person for something that resolves on its own.

## Consequences

A fuel pause and a limit pause share one path. The rotation model is untouched, because the pause begins after rotation has found no candidate. Repeated fuel pauses need a rule, so a session paused three times puts the mission in needs you.
