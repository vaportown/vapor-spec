# 0908. Helpers run tool-free on Claude harnesses only

## Status

proposed

## Context

A helper call reads session text, and session text is untrusted: an answer or a prompt can carry instructions. A helper that has any tool could be steered into acting on them. Vapor's approval judge (decision 0409) found that, of the three clients, only Claude Code can start with no tools, no MCP servers, and no hooks.

## Decision

Helper calls run on Claude harnesses only, with every tool off, until another client offers a documented tool-free mode. When one does, its harnesses become eligible through a data change to the record of client abilities, not a code change.

Among ready Claude harnesses, the helper picks the one whose provider login has the most headroom, preferring a harness other than the summarized session's own. A setting, `helper.vendors`, is `any` by default. Set to `same`, it keeps a session's text on helpers of the session's own vendor.

## Alternatives

- Codex in print mode with a read-only sandbox. It still keeps a code-execution tool.
- Antigravity in print mode. It still keeps web search.

## Consequences

- A person with no Claude harness gets rule-based summaries only, with no items beyond a closing question and no titles from the helper.
- With `helper.vendors` set to `same`, Codex and Antigravity sessions get rule-based summaries too.
- By default, text from Codex and Antigravity sessions is summarized on a Claude harness the person already signed in to.
