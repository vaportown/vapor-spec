# 0501. Component contracts, fixtures, and a gallery on every surface

## Status

proposed

## Context

The Mac app has three session rows, three status marks, and three meters. It renders 56 snapshots and compares none of them. "Needs you" is an amber warning glyph on the Mac and a raised hand in the accent colour in Vapor Browser. The owner asks that vapor-ui revisit every component, layout, and interaction.

## Decision

Each shared component has one contract: its props, children, events, sizes per size class, terminal form, fallback, and accessibility role. Every component has fixtures for six states: loading, empty, error, populated, overflowing text, and narrowest size. Each surface draws every fixture of every component it implements, and CI compares the drawing with a stored baseline.

A component's props only grow. An incompatible redesign takes a new name, and the old name stays until no stored view uses it. A ledger lists every legacy implementation with its replacement, and the count not yet redesigned only falls. One status mark, with one named semantic glyph ID and one colour token, shows needs you everywhere.

Forbid raw Unicode Private Use Area (PUA) Nerd Font codepoints in `vapor-ui` tokens and `ViewDescription`s in favour of named semantic glyph IDs (`ui.glyphs.no-raw-pua`), which each surface maps to SF Symbols, native vector icons, or terminal glyphs (with non-PUA Unicode fallbacks when Nerd Fonts are absent). To avoid breaking released v1 apps or `sync.facets.typed-fields` (decision 1612), keep legacy `session-art.fallback_glyph` populated with a non-ASCII, non-PUA Unicode symbol while adding semantic `glyph_id` additively across client and Relay facet allow-lists.

## Alternatives

- Contracts as hand-written JSON Schema. A second source beside the validator's types.
- Documentation pages with no gate. They drift.
- Review by eye. It does not scale to five surfaces.

## Consequences

- PNG baselines live in the repository and need a macOS runner.
- A redesign shows as a baseline diff in its pull request.
- Neighbouring layers, such as vapor-trail-ui's session components, add their contracts to the same catalog.
