# 0600. One Markdown core on a parser with source offsets

## Status

proposed

## Context

Before this design, no Vapor repository parsed Markdown. Every surface needs the same block tree, so the terminal, the Mac app, and the iOS app agree on what a body says and where each block starts. The core needs a source range for every parser event, the GitHub extensions (tables, task lists, footnotes, alerts), a small pure Rust build, and control over streaming. Agent output can be very large or deeply nested.

## Decision

Build the Markdown core in Rust on `pulldown-cmark` with offset events, and write the block tree, the stream stabilizer, the masking pass for math and directives, and the extension points in our own code above it. The wire carries Markdown source, and each surface parses it with the same core: the terminal links it directly, and Apple surfaces reach it through the app core framework. A block over a size, depth, or time budget becomes unformatted text, and no text is dropped. A table too wide for its space draws each row as header and value records instead of clipping.

## Alternatives

- `comrak` gives an AST and the widest extension set, with a larger build and no advantage for re-parsing only the open tail.
- `markdown-rs` has little upstream activity.
- Native parsers per surface (Foundation's Markdown attributed strings, `swift-markdown`) lack math and alerts, have no extension points, and give each surface a different result.
- Sending parsed block trees on the wire fixes every Markdown improvement into wire fixtures that released hosts replay, grows payloads across the relay, and still needs the source for copying.

## Consequences

- A parser upgrade can change block trees, so a golden corpus pins them and an upgrade is a reviewed fixture change.
- Two surfaces can run two core versions, so the corpus ships with each SDK release and each surface tests against it.
- A parser change reaches Apple surfaces only with the next release of the app core framework.
- If a trial over the corpus shows a tree the parser cannot produce, `comrak` is the fallback behind the same block types.
