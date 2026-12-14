# 0404. Store plan notes in trail metadata and envelope prompt context on resume

## Status

proposed

## Context

Prepending a multi-hundred-token plan note directly to the person's first interactive prompt clutters the terminal echo and native client transcript on every session start, and managed Codex harnesses accept almost no custom system-prompt flags. At the same time, whenever Vapor does inject context into a prompt (such as a switch or resume continuation, or when explicitly requested), trail adapters need deterministic boundaries so Vapor's text is never mistaken for the person's prompt.

## Decision

The router composes the plan note from a fixed template: an advisory line, the route and the rule, each grade with the level it matched, the constraints, and, in ultra mode, the split and the lane limit. By default, Vapor stores the plan note as structured metadata on the routing record in the trail (readable through `vapor` CLI commands and recaps) and keeps it out of interactive prompt context unless carrying continuation context across a switch or resume or when requested. The primer travels in each client's own instructions channel (decision 0110). Whenever Vapor places Vapor context into prompt text, it wraps that text in one versioned opening and closing envelope before the person's prompt so trail adapters decode it as Vapor-authored context apart from the person's words.

## Alternatives

- **Prepend the plan note to every interactive first prompt.** Clutters visible client prompts and spends extra input tokens on every interactive turn.
- **An appended system prompt.** Supported on one client only, and it persists across a resume.
- **Instruction files in the project.** Vapor writes no files into projects.
- **A one-line marker with no closing line.** A trail adapter cannot tell where Vapor's text ends and the person's begins.

## Consequences

- Interactive prompts stay clean by default while the plan note remains inspectable in the trail and available on switch or resume.
- Trail adapters decode the versioned Vapor context envelope wherever continuation or requested context is injected.
