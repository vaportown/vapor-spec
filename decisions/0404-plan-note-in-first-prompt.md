# 0404. The plan note travels in one envelope in front of the first prompt

## Status

proposed

## Context

No launch passes a system prompt today. A new launch flag can drop a launch out of fuel metering, and managed Codex harnesses accept almost no flags. Vapor already gives each session a primer that names its trail. Today Vapor's own continuation and mission prompts are counted as prompts from the person, because nothing marks where Vapor's text ends.

## Decision

The router composes the plan note from a fixed template: an advisory line, the route and the rule, each grade with the level it matched, the constraints, and, in ultra mode, the split and the lane limit. Everything Vapor types into a session sits in one envelope in front of the first prompt, on every provider: a versioned opening line, the plan note, and a closing line. The primer travels in each client's own instructions instead (decision 0110), because it is the same in every launch and the plan note is not. The person's prompt follows the closing line. Trail adapters decode the envelope as context that Vapor wrote. The same envelope carries the continuation after a switch.

## Alternatives

- **An appended system prompt.** One client only, and it persists across a resume.
- **Instruction files in the project.** Vapor writes no files into projects.
- **A plan note written by a model.** An extra call and no determinism.
- **A one-line marker with no closing line.** A trail adapter cannot tell where Vapor's text ends and the person's begins.

## Consequences

- A few hundred input tokens per session start.
- A Vapor Trail release whose trail adapters decode the envelope ships before any launch sends it.
