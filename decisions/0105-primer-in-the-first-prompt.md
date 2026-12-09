# 0105. The primer travels at the head of the first prompt

## Status

superseded by 0110

## Context

The owner wants each Vapor agent session preloaded with enough context about Vapor's concepts, such as the trail. Only one client has a system prompt flag for interactive sessions, and any new launch argument turns fuel metering off until the allowlist of metered launch shapes learns it. The router's plan note also goes in front of the first prompt. Today Vapor's own continuation and mission prompts are counted as prompts from a person.

## Decision

The primer is a few lines that open one marked block at the head of a started session's first prompt: a marker line with the trail id and session id, the commands that read the trail and its fuel, and a pointer to concept text generated from the glossary. The router's plan note follows inside the same block, and a closing line ends it. Adapters decode everything from the marker line through the first closing line as context from Vapor, and the text after it as the person's prompt. On a print-mode manager turn the primer leads the mission primer in whatever channel that primer uses. Every session Vapor starts also has its trail id in its environment.

## Alternatives

- Instruction files in the project. Vapor writes no files into projects today and should not start.
- Per-client flags and configuration keys. Three mechanisms, one of them blocked for managed harnesses, and each turns metering off until it is allowed.
- A skill installed into each harness. A useful later addition, and heavier to keep current.

## Consequences

The primer costs tokens on every started session and manager turn, so it stays under about a hundred words. A session a person starts by hand with no prompt gets only the environment variable until a client offers a channel that keeps metering on.
