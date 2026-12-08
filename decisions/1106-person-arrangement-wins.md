# 1106. The person's arrangement of the Field wins

## Status

proposed

## Context

Two actors arrange one Field panel: the person and the session's agent (decision 1105). Without rules, an agent could reopen a tab the person closed, pull focus while the person reads, or undo the person's layout in a loop.

## Decision

- The panel stores the person's and the agent's visibility choices apart. The person's choice wins whenever they have made one.
- A tab the person closed stays closed to the agent. An agent's attempt to reopen it is refused.
- A tab the person moves or renames becomes the person's, and the agent can no longer close or rename it.
- An agent's focus change yields while the person is typing in the session, or for 20 seconds after the person touches the Field. A yielded tab gets a dot instead of focus.
- A switch per session or mission turns agent arrangement off. A setting holds its default for new sessions, and it starts on.
- No Field change moves keyboard focus out of the composer or the timeline.

## Alternatives

- Last writer wins. The agent could undo the person's arrangement in a loop.
- Agent changes as suggestions only. The agent is meant to choose, so a suggestion falls short.

## Consequences

- The app reports Field activity to the daemon with its presence reports, so the daemon can apply the 20-second rule.
- A yielded focus shows as a dot, so nothing the agent asked to show is lost.
