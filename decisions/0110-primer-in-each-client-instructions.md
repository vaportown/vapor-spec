# 0110. The primer travels in each client's own instructions

## Status

accepted

## Context

Decision 0105 put the primer at the head of the first prompt. A session a person starts with no prompt, the most common start, then gets no primer. Each supported client has since been shown to take instructions at launch without touching the person's files: Claude Code through `--append-system-prompt`, Codex through the `developer_instructions` setting, which reaches the model as a developer message, and Antigravity through `--add-dir` naming a folder whose `AGENTS.md` it loads as an always-on rule. A launch argument turns fuel metering off only when the metering check does not recognize it, and a fixed text can be recognized exactly. The owner approved this delivery on 2026-12-09.

## Decision

The primer is a fixed text of about a hundred words, the same in every launch of one Vapor version. Vapor gives it to every client it starts, the first and each one after a switch, through that client's own instructions channel. An owner's own appended system prompt is kept with the primer after it; an owner's own Codex `developer_instructions` is left alone and no primer is sent. A launch that runs a wrapper program instead of the client gets no primer. The metering check sets the primer's exact arguments aside. The primer points at a command that prints the full reference for an agent in a Vapor session. A session started with `--no-primer`, or with `VAPOR_PRIMER` set to an off value, gets no primer. The primer describes Vapor itself and tools a Vapor user may have installed, never rules for one project or one person.

## Alternatives

- The head of the first prompt (decision 0105). It misses sessions started with no prompt, and a trail adapter must decode it before any launch sends it.
- Instruction files in the project or the client's global settings. Vapor writes no files there.
- A skill installed into each client. It must be installed and kept current in every profile, including profiles Vapor creates.

## Consequences

- The primer costs about a hundred and fifty input tokens on each turn of every session Vapor starts.
- The primer is not text in the person's prompt, so trail adapters need no change to keep it out of the person's prompts.
- A per-session value, such as `VAPOR_SESSION_ID` (the sole session-identity environment variable) or the trail id, cannot go in the primer. It goes in the session's environment.
- The plan note, which differs per session, is stored in trail metadata and wrapped in a prompt envelope only on switch or resume or when requested (decision 0404).
