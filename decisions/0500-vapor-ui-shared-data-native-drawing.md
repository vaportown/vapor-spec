# 0500. vapor-ui shares data and each surface draws natively

## Status

proposed

## Context

Five surfaces use three toolkits: SwiftUI in the Mac app, the menu bar, and the iOS app; layer-backed AppKit in Vapor Browser; and a terminal UI in Rust. The owner wants one cross-platform framework for all of them, mostly for internal reuse.

Today one shared change crosses three repositories, three to five pull requests, and two release tags. Tokens are authored in the CLI repository and reach Swift as a release asset pinned by hash. The Apple framework is built only on tags. Vapor Browser depends on the Mac app's package for nine colours and so resolves its machine learning and update packages. The node format of plugin views is defined twice, once in Rust and once in a hand-written Swift decoder.

## Decision

vapor-ui shares data and ships native building blocks. The data is tokens, component contracts with fixtures, view descriptions, registries of named queries and actions, key maps, and flows. Each surface draws that data with its own toolkit: one Swift package for Apple surfaces and one Rust crate of terminal widgets. The web takes generated tokens only.

The authored sources, the generator, the committed generated outputs, the Swift package, and the Rust crates live in one new public repository. Consumers follow it by revision, and a bot opens each revision update. The daemon validates view descriptions against the catalog compiled into it, so a new component, prop, query, or action reaches stored views with a daemon release, while a token value or a change to how a component draws needs no CLI release.

## Alternatives

- A shared renderer in Rust that draws every surface. It loses native text, accessibility, and scrolling on Apple surfaces.
- A web view on every surface. Same losses, and Vapor Browser's security windows would host a second web stack.
- Keep Rust in the CLI repository and move only Swift. Tokens would keep crossing repositories on a release tag.
- Put vapor-ui inside the CLI repository. Swift package consumers would clone the whole CLI repository.
- Load the catalog into the daemon at run time. A newer app could widen what the daemon accepts, and validation would stop being a property of the installed daemon.

## Consequences

- A new component needs up to three implementations, held equal by contracts, fixtures, and gallery baselines.
- A new repository to set up and protect, with its own forbidden-dependency check and the spec pin from its first commit.
- The CLI repository's supply-chain policy gains one reviewed git source.
- A token or drawing change is one pull request. A new component also waits for a daemon release before stored views may use it.
