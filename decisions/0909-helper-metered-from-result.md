# 0909. Helper calls are metered from the client's result

## Status

proposed

## Context

A client that keeps its session files after a helper call would leave a transcript. Vapor Trail's discovery would find it, mint a trail for it, and list it as a session the person never started. Without a transcript, the usual fuel meter has nothing to read.

## Decision

Helper calls run with session persistence off, so they leave no transcript. The daemon reads the token usage and model from the JSON result that the client prints at the end of the call, and prices it with the same rate table and price basis as session fuel (decision 0103). Because the daemon reads a process it started, no route accepts a fuel reading from a caller.

Each call writes one row with no text: tier, purpose, what it was charged to, harness, provider login, model, times, status, token counts, and a hash of its input.

## Alternatives

- Keep persistence and filter discovery by folder. It is fragile, and it leaves files on the machine the person never asked for.
- Leave helpers unmetered, as the approval judge is today. Their cost would be invisible to the person and to the quota forecast.

## Consequences

- Launch plans are metered by their arguments (decision 0405). Helper plans gain a second method, metering from the result, and a test asserts that every helper plan has the no-tool flags and no persistence.
- The provider login's usage includes helper calls, so the quota forecast sees them.
