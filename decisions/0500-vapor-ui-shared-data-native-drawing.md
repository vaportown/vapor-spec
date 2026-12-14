# 0500. vapor-ui shares data and each surface draws natively

## Status

proposed

## Context

Five surfaces use three toolkits: SwiftUI in the Mac app, the menu bar, and the iOS app; layer-backed AppKit in Vapor Browser; and a terminal UI in Rust. The owner wants one cross-platform framework for all of them, mostly for internal reuse.

Today one shared change crosses three repositories, three to five pull requests, and two release tags. Tokens are authored in the CLI repository and reach Swift as a release asset pinned by hash. The Apple framework is built only on tags. Vapor Browser depends on the Mac app's package for nine colours and so resolves its machine learning and update packages. The node format of plugin views is defined twice, once in Rust and once in a hand-written Swift decoder.

## Decision

vapor-ui shares data and ships native building blocks. Consolidate legacy `theme.toml` into `vapor-ui/tokens/vapor.tokens.json` with zero-dependency codegen as the single source of truth across all four DTCG appearances plus the `linen` and `fjord` panel palettes (including all 11 chrome and overflow-provider roles from legacy `theme.toml` with `index256` and `ansi16` terminal fallbacks, viewport thresholds, and key maps) and the three semantic typeface roles (`ui`, `reading`, and `code`) (`ui.tokens.single-source`). Alongside tokens, `vapor-ui` holds component contracts with fixtures, `ViewDescription` schemas, registries of named queries and actions, semantic glyph IDs, key maps, and flows. Each surface draws that data with its own toolkit: one Swift package for Apple surfaces, native desktop and mobile toolkits on Windows, Linux, and Android, and one Rust crate of terminal widgets. The web takes generated tokens only.

The authored sources, the zero-dependency generator, the committed generated outputs, the Swift package, and the Rust crates live in one public repository. Consumers follow it by revision, and a bot opens each revision update. Link the pure-Rust zero-I/O `vapor-ui` catalog validator into both `vapord` and `vapor-app-core` so each local store writer (`vapord` on desktop hosts and `vapor-app-core` on offline mobile devices for `1312` local apps) validates `ViewDescription`s against its compiled-in catalog and never accepts a catalog from a caller, surface, or peer (`ui.catalog.daemon-version+2`). A new component, prop, query, or action reaches stored views with a host or client release that embeds the updated validator, while a token value or a change to how a component draws needs no schema change.

## Alternatives

- Keep `theme.toml` in the CLI repository beside `vapor.tokens.json`. Two token authorities would drift across terminal `index256`/`ansi16` fallbacks, panel palettes, viewport thresholds, and typeface roles.
- A shared renderer in Rust that draws every surface. It loses native text, accessibility, and scrolling on Apple surfaces.
- A web view on every surface. Same losses, and Vapor Browser's security windows would host a second web stack.
- Keep Rust in the CLI repository and move only Swift. Tokens would keep crossing repositories on a release tag.
- Put vapor-ui inside the CLI repository. Swift package consumers would clone the whole CLI repository.
- Load the catalog into `vapord` or `vapor-app-core` at run time from a caller or peer. An untrusted or newer caller could widen what a local store writer accepts, and validation would stop being a property of the installed binary.

## Consequences

- A new component needs up to three implementations, held equal by contracts, fixtures, and gallery baselines.
- A new repository to set up and protect, with its own forbidden-dependency check and the spec pin from its first commit.
- The CLI repository's supply-chain policy gains one reviewed git source.
- A token or drawing change is one pull request. A new component also waits for a daemon release before stored views may use it.
