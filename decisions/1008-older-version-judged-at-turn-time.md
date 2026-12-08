# 1008. An older model version is judged at the time of the turn

## Status

proposed

## Context

Vapor asks for the latest version of a model family (decision 1007). A client can still run an older one: a person or a routing rule pinned an exact id, the provider fell back to an older model, a resumed conversation kept its model across a release, or a catalog lagged a release. Vapor should report when the rule did not hold, without marking all of history each time a new version ships.

## Decision

The latest version of a family at a time is the highest version Vapor had evidence of by then. Evidence is a release date in models.dev, the first use of that version in any trail, or the first harness offer that listed it. Observed use counts because catalogs lag releases by days.

Each turn's model is compared with the latest version at the turn's start. A turn on a lower version is marked older, with a reason:

- `pinned`: the request named that exact older id.
- `fallback`: the request named the newer version or an alias, and the model call reports an older one.
- `resumed`: the segment resumed a conversation that kept its earlier model.
- `unknown`: none of the above.

## Alternatives

- Judge every turn against today's latest version. Every old turn gains a marker after each release.

## Consequences

- History stays quiet: a turn made on what was then the newest version stays unmarked.
- Each deviation is reportable with its reason, through the turn's detail and `vapor trail doctor`.
- The table of known versions merges across the person's hosts by keeping the earliest evidence, which merges exactly.
