# 1602. A mission is drawn by its shape

## Status

proposed

## Context

The owner wants one list and most prompts to look as sessions do today.

## Decision

An ephemeral mission that has had at most one session is drawn as that session, in the state that session would show today, with no mission name or controls. Only the mission ending, or a Decision waiting on the person, changes that state. Anything else is drawn as a mission. Shape changes only by the person's act or a second session, never by state.

## Alternatives

- Draw by whether the definition differs from the default: a self-changed quick prompt would jump shape without the person acting.
- Draw by open sessions now: a group with one session left would flip to a session.

## Consequences

- A table test pins that a session-shaped row shows exactly what today's session line shows.
