# 0902. Mid-turn responses are shortened by rule

## Status

proposed

## Context

A mid-turn response is a message the agent writes before it runs more tools in the same turn. Most are a single line under 200 characters, and the next record replaces it on the activity line within seconds. The owner allowed simple shortening for these messages.

## Decision

Vapor shortens a mid-turn response by rule. It takes the unformatted text of the first paragraph, cuts at the last sentence end within 140 characters, else at a word within 140 characters with an ellipsis, and then redacts secrets. The result is the headline of the activity line (decision 0901) and the turn's mid-turn summary.

Like the activity line, the mid-turn summary is a frame. It is computed when read, never stored, and never synced as a row.

## Alternatives

- Send long mid-turn messages, and only those, to a helper model. Rejected for its fuel cost, and because the next record replaces the line anyway.

## Consequences

- A long mid-turn message shows its first 140 characters, cut at a sentence or a word.
- Mid-turn summaries cost no fuel and send nothing off the machine.
