# 1014. The error signature is derived text

## Status

proposed

## Context

Search needs one normalized line for each failed tool result, so that the same error in two sessions matches. Vapor sorts session data into three classes. Facts hold no sentence text. Derived text, such as summaries, titles, needs-you items, and these error lines, is written by Vapor from a session's words and lives in its own file. Content is the session's own words. An error line comes from tool output, so it is text, even though the facts extractor (decision 1000) is the code that finds it.

## Decision

The extractor computes the signature in its usual pass: the first line that matches an error pattern, or else the last non-empty line, with secrets scrubbed, absolute paths made project-relative, ids, long numbers, and hex runs replaced, and the result cut to 160 bytes.

It writes the signature to the `error_signatures` table in `trail-digest.db`, the file that holds derived text, and only while the `trail.derived` setting is on. The trail index keeps a count of failed results per turn, which needs no text.

## Alternatives

- Store the signature as a fact column in `trail.db`. The facts store would then hold text, and turning derived text off could not delete it with one file.

## Consequences

- The facts store holds no context text.
- Turning `trail.derived` off stops the step and deletes the file with every signature in it. Turning it on again fills the table from sources that can still be read.
- A change to the rule marks trails stale, and the recompute replaces their rows.
- Signatures sync to the person's other devices with the rest of the derived text.
