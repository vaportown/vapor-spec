# 0908. Helpers run in qualified tool-free modes across providers

## Status

proposed

## Context

A helper call reads session text, and session text is untrusted: an answer or a prompt can carry instructions. A helper that has any tool, web search, or MCP server could be steered into acting on them. Restricting helpers exclusively to Claude starved Codex-only and Antigravity-only hosts of automatic turn summaries, chapter titles, and approval judging. Each of the three clients supports an isolated headless invocation when launched with explicit tool-disabling flags and output-stream enforcement.

## Decision

Helper calls run across qualified tool-free light-tier and judge launches on all three providers, in a private scratch directory with session persistence disabled and output-stream checks that abort immediately if any tool call or MCP event appears:

- **Claude (`Sonnet` for summaries/titles):** print mode with all tools, MCP servers, and hooks disabled.
- **Codex (`Terra` for summaries/titles):** headless exec mode with read-only sandbox, `--disable web_search`, and `-c mcp_servers={}`, aborting on any tool or MCP JSONL event.
- **Antigravity (`Hydrogen` for summaries/titles):** isolated tool-free headless invocation, skipped whenever the harness's exclusive slot is in `ExclusiveSlotState::Switching` so a background helper never races an interactive slot switch.

Helper selection strictly enforces `helper.vendor-setting` (`helper.vendors = same` keeps session text on the session's own vendor; `any` rotates across eligible qualified families per decision 0914), checks login headroom, and holds a pool lease while running.

## Alternatives

- Claude-only helpers. Leaves Codex-only and Antigravity-only users without automatic chapter titles or turn digests.
- Codex or Antigravity print mode without disabling `web_search` and `mcp_servers`. Exposes untrusted session text to exfiltration through search queries or user MCP tools.

## Consequences

- Hosts signed in to any supported provider get automatic turn digests and chapter titles when `trail.derived` is on, while respecting `helper.vendors` and exclusive-slot switches.
- If no eligible harness has headroom or passes vendor policy, Vapor falls back to deterministic rule-based summaries without failing the session.
