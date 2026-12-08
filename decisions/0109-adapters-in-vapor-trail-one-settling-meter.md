# 0109. Adapters live in Vapor Trail, and one setting moves settlement

## Status

proposed

## Context

Decision 0108 assumed that Vapor Trail was a Python package that would retire in stages. Vapor Trail 0.2.0 (`vaportown/vapor-trail` pull request 8) is a Rust port instead: one self-contained `trail` binary and an MIT crate that keep 0.1's command forms, output bytes, exit statuses, and database format. Its differential checks replay the last Python release's tests call by call and fuzz both versions with the same transcripts. Vapor stages that binary beside its own executables and runs it everywhere it ran the Python package (`vaportown/vapor` pull request 95), so metering fuel no longer starts Python. Vapor Trail stays a standalone command under the MIT licence.

Vapor Trail's index already reads all three clients' files and holds the metering rules that are expensive to rebuild. It writes database rows rather than trail events, opens files itself, and compiles its own SQLite. Linked into the daemon as it stands, it would bring a second SQLite build that Cargo refuses to link beside the daemon's, and file access into the layer that must stay pure. Code in the daemon's workspace carries the workspace licence, which a standalone MIT command cannot take in. Adapters written there would leave Vapor Trail with its own second reader of the same files for as long as it ships.

## Decision

The adapters, the trail event model and its wire types, the trail id function, usage normalization, and the price table live in one pure crate in the vapor-trail repository, under MIT. The crate opens no file, network connection, or database. Vapor Trail's binary and the daemon both use it, and the daemon's wire crate re-exports its wire types. The trail store, its routes, and the CLI's trail verbs stay in the daemon's workspace.

Vapor depends on that crate at the revision of one Vapor Trail release and stages the binary from the same release, so the staged binary and the daemon decode and price with the same code and the same price table.

Vapor Trail's index moves onto the adapters in a release of its own. Its differential checks then compare the database the new code writes with the one the previous release writes. Every intended difference is listed with a fixture that shows it, as Vapor Trail lists departures from 0.1 today.

One setting names the source of settled fuel: the receipt that the staged binary computes, a shadow stage in which the daemon also settles each mission run from its store and records any difference, or the daemon's store. The setting moves to the store only after the daemon reproduces the binary's settled figures on shared fixtures and on live mission runs, apart from listed differences.

`vapor trail` runs the verbs that only Vapor has natively. A verb that Vapor Trail also has runs natively only when its first argument is a trail id or a session id and the daemon serves the trail routes. Every other form passes to the staged binary unchanged. No later stage flips that default, because the binary stays. A CI test replays every documented Vapor Trail form through `vapor trail`, against an older daemon and a current one.

## Alternatives

- **New adapter crates in the daemon's workspace, as 0108 planned.** Two readers of each client's files, under two licences, for as long as Vapor Trail ships.
- **Link Vapor Trail's crate into the daemon as it is.** Two SQLite builds in one link, file access in the pure layer, and database rows where the store needs trail events.
- **Run the binary for every read.** One process per page, and its output becomes a second wire format beside the trail routes.
- **Publish the crate to a public registry and depend on a version.** Possible later. A pinned revision needs no registry credentials and follows the rule decision 0500 sets for vapor-ui.
- **Move settlement to the store at once, since both use one crate.** The store adds tailing, segments, and lanes that the receipt does not have, and mission budgets ride on the figure.

## Consequences

- Decision 0108 is superseded. Its rules for one settling meter, listed differences, and parity evidence carry over. Its Python stages, the shadow comparison against Python, and the retirement of Vapor Trail's commands are moot.
- A change to an adapter takes a Vapor Trail release and then one Vapor change that moves both pins together. A check in Vapor fails when the staged binary and the crate revision name different releases.
- The daemon grows by the adapters, the price table, and a decoder for compressed files, and not by a second SQLite. Its size budget measures that.
- The rule that only adapters read native formats keeps one exception, the current fuel meter, until Vapor Trail's index runs on the adapters. Vapor's own handoff readers and route observer fold into adapters as before.
- Vapor Trail's documented command forms keep their meaning through `vapor trail` with no end date. A Vapor Trail release that changes what one of its own forms means says so in its notes, as decision 0806 requires for the provider words.
