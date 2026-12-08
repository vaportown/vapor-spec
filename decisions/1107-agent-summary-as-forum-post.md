# 1107. An agent's summary of its work is a Forum post

## Status

proposed

## Context

The owner asked that a session's agent show short, high-signal summaries of its work in the Field. Those summaries need a home, a format for prose, and a way to open in a tab.

## Decision

A summary is a Forum post about the session, written with `vapor field tab open --report` and shown in a tab through Forum's thread view. A later report from the same session replaces the post in that tab. The agent is told to write one at the end of a substantial turn: what changed, links to pull requests and files, and what is left, in under 200 words.

## Alternatives

- A view description the agent writes. It would need the person to accept each one (decision 0503), and a layout is a poor carrier for prose.
- A new note record. It would make a second place for session prose beside Forum.

## Consequences

- Reports are searchable with the rest of Forum and link to the session by reference (decision 0701).
- Reports work only when the Forum plugin is enabled. Without it, `--report` refuses and the agent's instructions leave it out.
