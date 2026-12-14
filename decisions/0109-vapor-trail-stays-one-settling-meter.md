# 0109. Link `vapor-trail-core` in-process and keep the standalone CLI aligned

## Status

proposed

## Context

Decision 0108 assumed that Vapor Trail was a Python package that would retire in stages. Vapor Trail is a Rust workspace instead (`vaportown/vapor-trail`): a pure-Rust zero-I/O library crate (`vapor-trail-core`) under MIT and a standalone CLI binary (`trail` / `vapor-trail`). Spawning a `vapor-trail` subprocess per event or tick during continuous live session metering (`fuel.session.running`) and mission fuel budget enforcement (`mission.fuel.stop`) wastes CPU and process-creation overhead on busy hosts, whereas linking a crate that opens SQLite directly would duplicate SQLite linkage inside `vapord`.

## Decision

`vapord` and `vapor-providers` link the pure-Rust zero-I/O `vapor-trail-core` crate from `vaportown/vapor-trail` directly in-process for live session metering, mission fuel stops, native format adapters, price-book sanity validation, and settlement. `vapor-trail-core` opens no file, network connection, or database; the daemon supplies bytes and dated price snapshots from its own store.

The optional standalone `vapor-trail` CLI binary remains supported for standalone export, offline inspection, and pass-through CLI forms (`trail.cli.staged-forms+2`). Both `vapord` and the standalone CLI compile against the same pinned `vapor-trail-core` revision and embedded release price snapshot, so in-process metering and standalone CLI exports never price from different tables.

`vapor trail` runs the verbs that only Vapor has natively. A verb that Vapor Trail also has runs natively when its first argument is a trail id or a session id and the daemon serves the trail routes, while other forms pass through to the standalone binary when installed.

## Alternatives

- **Spawn the standalone binary on every live tick or page read.** Adds per-event subprocess overhead on active sessions and turns CLI stdout into a hot-path internal wire format.
- **Duplicate adapter and pricing math in two separate crates.** Risks silent fuel drift between `vapord` mission stops and `vapor-trail` exports.
- **Link a trail crate that opens files and compiles its own SQLite.** Pulls duplicate SQLite builds and I/O into the pure pricing and adapter layer.

## Consequences

- Decision 0108 remains superseded. Live session fuel metering and mission reserve stops run in-process in microseconds with zero subprocess spawning.
- A check in Vapor verifies that any staged standalone `vapor-trail` binary and the linked `vapor-trail-core` crate match the same release revision.
- Vapor Trail's documented command forms keep their meaning through `vapor trail` (`trail.cli.staged-forms+2`).
