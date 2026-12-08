# 0603. Agent output is untrusted on every surface

## Status

proposed

## Context

A timeline shows text that an agent, a tool, or a web page wrote. Known failure modes include data leaving through remote image URLs, links whose text disguises their target, invisible characters in paths and commands, terminal control sequences, and HTML that hides content. Attachments can claim to be images and hold other bytes.

## Decision

The same rules hold in the Markdown core and on every surface:

- No remote resource that Markdown names is fetched, and no link opens, until a person acts.
- When a link's text differs from its target, the full target is shown first. A scheme that is neither a web scheme nor Vapor's own needs confirmation.
- Bidirectional controls, zero-width characters, and tag characters are removed from link targets and paths, and drawn as visible marks in commands, diffs, and requests.
- Terminal control sequences are neutralized.
- Raw HTML draws as text, except for a few inline tags that map to text styles.
- A field marked unformatted is never parsed as Markdown.
- A diagram renderer never fetches and never runs code.
- An attachment draws as an image only after Vapor checks its bytes against the allowed image types.

## Alternatives

- Rules chosen by each surface drift apart over time.
- Trusting text from the person's own agents ignores tool output and fetched pages, which reach the same text.
- Sanitized HTML rendering needs an HTML engine on every surface, the terminal included. Dropping HTML hides what the agent wrote.

## Consequences

- Remote images never load on their own, and some links need one more step.
- An HTML block such as `details` draws as its tags and text.
