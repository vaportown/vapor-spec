# 1000. Session facts are computed from the trail and stored with it

## Status

proposed

## Context

Vapor needs facts about every session: the links it touched, the pull requests and commits it referred to, its project, the models and efforts it used, its fuel per turn, and aggregates that compare it with other sessions. None of these needs a model to work out. They could be computed on every read, kept in a separate database, or stored beside the trail index.

Client files do not last. Claude Code removes old transcripts after 30 days, and a fact computed on read disappears with its source. Comparing one session with 50,000 others would also mean decoding every one of them on each read.

## Decision

One pure extractor reads trail events in the same pass in which the trail store decodes a source (decision 0101). It never opens a client's files itself. It writes its results as rows in new tables of the trail index, `trail.db`, keyed by trail, turn, and fact.

Two inputs come from outside the session: what a local probe found in a working folder (its git remotes, root commits, and package manifests) and what a forge answered when the person allowed Vapor to ask (decision 1003). Vapor first appends each as its own trail event, with an idempotency key, and the extractor reads it from there. So a fact is a function of trail events alone, and a recompute on any host reaches the same answer.

Each row stores the extractor's revision. When the extractor or an adapter improves, the store marks the affected trails stale and re-extracts them at idle, newest first. When a source has expired and was not retained, its facts stay at their old revision and are marked frozen.

## Alternatives

- Compute facts on every read. No fact outlives the client's sweep, and a comparison across 50,000 sessions decodes all of them.
- Keep a separate facts database. It is a second store to keep consistent with the trail index, with no gain.

## Consequences

- Facts recompute when parsers improve and freeze when their sources expire.
- Ingest costs one extra pass over events that are already decoded.
- Facts never hold the session's sentences. The one text value the extractor computes, the error signature, is stored elsewhere (decision 1014).
