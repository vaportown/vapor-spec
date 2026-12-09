# 1903. Transfer by a sealed carry

## Status

proposed

## Context

Moving a mission must move what decides its future behaviour, and nothing that is the person's own files or credentials.

## Decision

An orderly transfer quiesces, seals, releases, claims, and resumes in that order, each step recorded and each cancellable without loss before release. The mission's deciding state moves as one sealed document named by its hash, verified before claiming, and imported at most once even across a crash; child missions move with it. Nothing from a former claim holder's earlier tenure is answered, fired, or counted again when the mission returns. A request to move later is used at most once, only at the claim the person saw, before it expires, and never after it was cancelled. A transfer never copies files, credentials, tokens, harness logins, or transcripts; each host keeps the journal of its own tenure. A phone shows where missions run and starts or forces moves, and never holds a claim or runs a mission.

## Alternatives

- Syncing the whole journal: quota on every step, and prompt text exposed beyond what a transfer needs.
- Moving sessions by copying transcripts: breaks "only Vapor records sync, never files".
- Moving ephemeral missions: an ephemeral mission is its one conversation.

## Consequences

- Sessions continue on the new host as new conversations from their summaries.
