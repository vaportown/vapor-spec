# 0913. Read a session by chapter

## Status

proposed

## Context

A sequence of short turn summaries can still take hours to read. A person returning to a session wants to see what changed and where the work stands.

## Decision

Extend the final digest in decision 0903. Give the helper the current turn, the current chapter's running summary, and the preceding chapter's final summary when available. Give each input a separate field. The helper returns a short turn summary, its outcome and extracted items, a choice to continue or start a chapter, and the resulting chapter summary. The first finished turn starts a chapter. When a turn starts another, its chapter summary covers only the new objective.

A tool change, harness switch, or overnight pause can happen during one objective. A new objective can start without any of those signals. Keep a separate sequence per trail lane. Show the main lane in the session reader.

Apply the result against the exact turn revision and predecessor used as input. Commit the turn summary, chapter membership, and updated rollup together. Identify a chapter by its opening turn within its lane. A duplicate result leaves the reader unchanged. If an earlier turn changes, rebuild its affected suffix in trail order before presenting that suffix as current. A later result arriving first waits for its predecessor. While the helper is unavailable, the existing fallback can show a turn with its chapter pending.

The chapter and turn summaries are derived text under decision 0911. Cite the turn by its existing trail reference. An unavailable source leaves that reference unavailable. The reader never saves another copy of the original to make the link work. A helper result cannot create or reopen a declared question. Use the existing decision record for a live question and its resolution, even when an older summary mentions the question.

Make `chapter summary -> turn summary` the default folded reading level (`session.turn.fold+3`). Reading a chapter expands its turn summaries, showing the latest turn once when the current chapter expands. Expanding any turn summary reveals that turn's full prompt, rendered Markdown response, verified attachments, and folded steps through trail reads whenever the content is available locally on the host or authorized via `trail content relay`. When a paired device is offline, `trail content relay` is off, or a by-reference transcript file is gone, expanding the turn displays an explicit unavailable state stating why rather than hiding the expansion control or caching a duplicate transcript copy. Keep the original session available from its Rex pane on supported desktops. This revises the turn-step reader in decision 0604. The source and accounting detail remain available to the tools that read the trail.

## Alternatives

One call per chapter update would send the same turn twice. Grouping by elapsed time would split a task each night. Inferring completion from a summary could hide a question that still needs an answer.

## Consequences

A Mission rule can consume the finished-turn event and request the digest when the helper runner can enforce the same privacy, ordering, and fuel limits. Its own internal helper work must never trigger another digest.

A regression case starts with a turn that finds a missing attachment, then a turn that fixes it on a different harness. Both belong to the same chapter. A third turn asks for a release announcement and opens another. Replaying the second turn leaves two chapters. If the third digest arrives first, its result cannot overwrite the first chapter. Resolving an attachment question in a new pane removes its action even while the first turn's summary remains readable.
