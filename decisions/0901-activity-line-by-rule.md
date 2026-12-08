# 0901. The live activity line is built by rule

## Status

proposed

## Context

While a turn works, each session row shows one line about what the agent is doing now. That line changes on every new record the client writes, often several times a second. Asking a model to write it would cost seconds of latency and fuel on every step, and would send session text off the machine for a line that is out of date moments later.

## Decision

A deterministic builder writes the line from the open turn's trail events, with no model. The line has a headline and up to three tool groups:

- The headline is the newest thinking text when the client wrote any, else the newest response, shortened to 140 characters at a word.
- Each tool call maps to a verb and an object by its normalized tool kind, from a phrase table: `Read 4 files`, `Running cargo test`. Calls of the same kind in a row merge into one group, and all groups together stop at 96 characters.
- A command shows its program and subcommand only, so no argument, token, or path reaches the line. A URL shows its host only.
- Secrets in any text that reaches the line are redacted.

The line carries the same signal level as the session's state (decision 0900), so a card needs no second source. It is a live frame, never a record: no store holds it and it never syncs as a row.

## Alternatives

- A model summary of the recent steps. It adds seconds of latency and fuel per step, and sends text off the machine for a line that is stale within seconds.

## Consequences

- The same trail events and builder revision always give the same line, so fixtures per client pin it.
- A new tool kind needs a row in the phrase table. Until it has one, it shows the client's native tool name.
