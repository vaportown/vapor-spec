# 1110. Editing a mission by chat returns a proposal

## Status

proposed

## Context

A person edits missions by chatting with a medium-tier model, so a person can change a schedule or a budget in one sentence instead of a form. Mission edits already have commands that are idempotent and carry the revision they expect, so a stale edit fails instead of overwriting.

## Decision

Each chat message is one helper call at the medium tier (decision 0908). The model gets the mission's definition, its schema, and the recent messages, has no tools, and returns a short summary and a guarded JSON Patch: a `test` operation precedes each change. Vapor applies the patch to a copy in a dry run, validates it with the mission command validator, and shows the person a field-by-field diff with the call's fuel. The person's Accept sends one ordinary mission edit command with the expected revision. Discard drops the proposal.

Each call is capped at 3 fuel and 60 seconds. Its fuel is recorded as overhead against the mission, never against a session (decision 1013), and counts toward the mission's fuel.

## Alternatives

- Give the model the CLI and let it run `vapor mission edit`. The edit would apply without the person, and a client running unattended with a shell is a wider risk.
- A form only. It loses the one-sentence edit that chat gives.

## Consequences

- Mission editing gains a dry run, and the journal records the id of the proposal behind an accepted edit.
- The chat messages are kept with the mission's records on its host. They are not a session: no trail, no cell, and no place in session comparisons (decision 0910).
