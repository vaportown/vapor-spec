# 0109. Vapor Trail stays, and one setting moves settlement

## Status

proposed

## Context

Decision 0108 assumed that Vapor Trail was a Python package that would retire in stages. Vapor Trail 0.2.0 (`vaportown/vapor-trail` pull request 8) is a Rust port instead: one self-contained `trail` binary and an MIT crate that keep 0.1's command forms, output bytes, exit statuses, and database format. Its differential checks replay the last Python release's tests call by call and fuzz both versions with the same transcripts. Vapor stages that binary beside its own executables and runs it everywhere it ran the Python package (`vaportown/vapor` pull request 95), so metering fuel no longer starts Python. Vapor Trail stays a standalone command under the MIT licence.

Vapor Trail's index already reads all three clients' files and holds the metering rules that are expensive to rebuild. It writes database rows where the trail store needs trail events, opens files itself, and compiles its own SQLite, so the daemon cannot link it as it stands.

## Decision

Vapor Trail stays a standalone command, and Vapor stages one pinned release of it. Wherever Vapor prices usage it uses the price table of that release, so the staged binary and the daemon never price from two tables.

Where the adapters and the trail event model live is not decided here. Two placements are open, and the owner chooses:

- **In the vapor-trail repository**, as one pure crate under MIT that Vapor Trail's binary and the daemon both use. Vapor depends on it at the revision of the release it stages. Vapor Trail's index then moves onto the adapters, and each client's files have one reader. An adapter change takes a Vapor Trail release and then a change in Vapor that moves both pins.
- **In the daemon's workspace**, as a pure crate beside the trail store, depending on Vapor Trail's crate for prices alone. Adapter changes ship with the daemon in one step. Vapor Trail keeps its own reader of the same files, and the two must be kept in agreement by tests.

In either placement the adapter crate opens no file, network connection, or database.

One setting names the source of settled fuel: the receipt that the staged binary computes, a shadow stage in which the daemon also settles each mission run from its store and records any difference, or the daemon's store. The setting moves to the store only after the daemon reproduces the binary's settled figures on shared fixtures and on live mission runs, apart from listed differences.

`vapor trail` runs the verbs that only Vapor has natively. A verb that Vapor Trail also has runs natively only when its first argument is a trail id or a session id and the daemon serves the trail routes. Every other form passes to the staged binary unchanged. No later stage flips that default, because the binary stays. A CI test replays every documented Vapor Trail form through `vapor trail`, against an older daemon and a current one.

## Alternatives

- **Link Vapor Trail's crate into the daemon as it is.** Two SQLite builds in one link, file access in the pure layer, and database rows where the store needs trail events.
- **Run the binary for every read.** One process per page, and its output becomes a second wire format beside the trail routes.
- **Move settlement to the store at once.** The store adds tailing, segments, and lanes that the receipt does not have, and mission budgets ride on the figure.

## Consequences

- Decision 0108 is superseded. Its rules for one settling meter, listed differences, and parity evidence carry over. Its Python stages, the shadow comparison against Python, and the retirement of Vapor Trail's commands are moot.
- A check in Vapor fails when the staged binary and any Vapor Trail code the daemon links name different releases.
- The rule that only adapters read native formats keeps one exception, the current fuel meter. The exception ends if Vapor Trail's index moves onto the adapters, and stands otherwise. Vapor's own handoff readers and route observer fold into adapters as before.
- Vapor Trail's documented command forms keep their meaning through `vapor trail` with no end date. A Vapor Trail release that changes what one of its own forms means says so in its notes, as decision 0806 requires for the provider words.
