# 1206. Search answers agents in two lines per hit

## Status

proposed

## Context

Agents pay for every token of tool output. Published work finds that the way a client delivers results matters as much as the retriever: on 116 LongMemEval questions, grep generally beat vector retrieval inside Claude Code, Codex, and another client (arXiv 2605.15184). Agents in all three of Vapor's clients run shell commands well.

## Decision

`vapor search` prints two lines per hit, about 40 tokens: the kind, the reference, the project, the date, the model, and the forge reference, then one summary line. A footer names the exact commands that fetch more, such as `vapor trail read <trail> --turn N`. Turns from one session are grouped, at most two per session, with a count of the rest.

The primer gets one sentence that tells an agent when to search: before work that may have a past, on an unexpected error, and before a decision a project may have made already. People get named queries for the search screen. Vapor builds no MCP server for search until one exists for other reasons.

## Alternatives

- JSON output by default. It costs three to four times the tokens. It stays available with `--json`.
- Full turn text in results. The agent pays for content it may not need.
- Inject search results into every prompt. It costs tokens on every turn, and in VibeMemBench 11 of 12 pairings with an existing memory system failed to beat no memory at all.

## Consequences

- The fetch commands, `vapor trail read` and `vapor search show`, must stay fast, and the end-to-end evaluation measures them.
- The primer sentence counts against the primer's hundred-word cap (decision 0105), and it ships only if agents given it succeed at least as often as agents without it.
