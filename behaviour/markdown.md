# Markdown

One Markdown core turns Markdown source into a block tree with stable block ids, and every surface draws from that tree. Agent output is untrusted, so the rules below also say what a surface never does on its own.

## Owner requirements

The owner calls rich Markdown rendering "foundational for chat interfaces" and asks vapor-trail-ui to "go deeper" for the clients' own syntax.

spec[markdown.rich.shared]
vapor-ui MUST provide rich Markdown rendering to every surface.
- status: accepted
- source: owner 2026-12-07
- applies: ui, tui, mac, ios, browser
- evidence: test

spec[markdown.client.every-form]
vapor-trail-ui MUST render every embedded syntax, attachment type, and link type that each supported client produces in its responses.
- status: accepted
- source: owner 2026-12-07
- applies: trail-ui, trail, ui
- evidence: test
- note: Owner: "support all the various embedded syntax and attachment and link types like any special things that can occur or be found from responses from codex/claude/antigravity".
- note: Milestone MVP

## One core on every surface

spec[markdown.core.one]
Every surface MUST draw Markdown from the block tree that the one Markdown core produces.
- status: proposed
- source: decisions/0600-markdown-core-parser.md
- applies: ui, tui, mac, ios, browser, forum
- evidence: test

spec[markdown.core.same-result]
For the same source, dialect, and annotations, the Markdown core MUST produce the same block tree on every surface.
- status: proposed
- source: decisions/0600-markdown-core-parser.md
- applies: ui, tui, mac, ios, browser
- evidence: test

spec[markdown.dialect.data]
Text conventions that differ by client MUST reach the Markdown core as dialect data.
- status: proposed
- source: decisions/0602-dialect-is-data.md
- applies: ui, trail
- evidence: test

spec[markdown.budget.degrade]
If a block exceeds a size, depth, or time budget, the Markdown core MUST emit its text unformatted and MUST NOT drop it.
- status: proposed
- source: decisions/0600-markdown-core-parser.md
- applies: ui
- evidence: test, budget

## Source ranges and streaming

Block ids and ranges count UTF-8 bytes, so the daemon's annotations and every surface key the same block the same way.

spec[markdown.source.utf8]
Block ids and source ranges MUST be measured in UTF-8 bytes on every surface.
- status: proposed
- source: decisions/0601-block-ids-from-source-offsets.md
- applies: ui, tui, mac, ios
- evidence: test

spec[markdown.stream.final-stable]
When the Markdown core marks a block final, later appended text MUST NOT change that block or its id.
- status: proposed
- source: decisions/0601-block-ids-from-source-offsets.md
- applies: ui
- evidence: test

## Links

spec[markdown.link.person-opens]
A surface MUST NOT open a link until a person acts on it.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios, browser
- evidence: test
- critical: yes

spec[markdown.link.target-shown]
When a link's visible text differs from its target, the surface MUST show the full target before it opens the link.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios, browser
- evidence: test, journey

spec[markdown.link.scheme-confirm]
When a link's scheme is neither a web scheme nor one of Vapor's own, the surface MUST ask the person to confirm with the full target shown.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios, browser
- evidence: test, journey
- critical: yes

spec[markdown.link.vapor-reference]
The Markdown core MUST read a link whose target is `vapor://` followed by a kind and an id as a link to the reference of that kind and id.
- status: proposed
- source: decisions/0602-dialect-is-data.md
- applies: ui, forum
- evidence: test
- note: Event subjects and Forum relations write references the same way. A turn or an item is a trail reference with the trail event id after `#`.

spec[markdown.file-link.one-form]
The Markdown core MUST turn a file reference written as a link to a path, as a file URL, or as a path in a code span into one file link with a path, a line, and a range.
- status: proposed
- source: decisions/0602-dialect-is-data.md
- applies: ui
- evidence: test

## Untrusted text

spec[markdown.remote.no-fetch]
A surface MUST NOT fetch a remote resource that Markdown names until a person acts on it.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios, browser
- evidence: test, journey
- critical: yes

spec[markdown.raw-markup.as-text]
A surface MUST draw raw HTML as text, except for a fixed list of inline tags that map to text styles.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios, browser
- evidence: test
- critical: yes

spec[markdown.text.invisible-stripped]
A surface MUST remove bidirectional controls, zero-width characters, and tag characters from link targets and paths.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios
- evidence: test
- critical: yes

spec[markdown.text.invisible-shown]
A surface MUST draw bidirectional controls, zero-width characters, and tag characters as visible marks in commands, diffs, and requests.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios
- evidence: test
- critical: yes

spec[markdown.text.control]
A surface MUST neutralize terminal control sequences in text from an agent before it draws that text.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, tui, mac, ios
- evidence: test
- critical: yes

spec[markdown.unformatted.not-parsed]
A text field marked as unformatted MUST NOT be parsed as Markdown.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, trail-ui
- evidence: test

spec[markdown.diagram.inert]
A diagram renderer MUST NOT fetch a resource or run code.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: ui, mac, ios
- evidence: test
- critical: yes

## Layout

spec[markdown.table.narrow]
When a table does not fit the width, the surface MUST draw every cell in another form and MUST NOT clip a cell.
- status: proposed
- source: decisions/0600-markdown-core-parser.md
- applies: tui, mac, ios
- evidence: test
