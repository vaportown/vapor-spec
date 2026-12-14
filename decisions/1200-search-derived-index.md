# 1200. Search lives in one derived index per device

## Status

proposed

## Context

Search has to cover two stores. Vapor Trail keeps sessions in `trail.db`, which stays on the host that ran them. Vapor Forum keeps posts in `vapor.db`, which syncs, and today's Forum search index sits inside that file. Search has to update as sessions run, and it has to be cheap to throw away whenever a summarizer or the ranking changes, because every such change means rebuilding the index.

Facts and summaries of sessions on the person's other hosts also reach a device through sync, so a device can search more than its own trails.

## Decision

Each device keeps one derived search database, `search.db`, plus a file of vector signatures, `search.vec`, alongside an isolated `prompt-history/search.db` dedicated strictly to the person's composer prompt-history search (decision 1210). The daemon's indexer fills `search.db` by reading the event log of decision 0200, and it holds only data derived from other stores: the device's own trails, the synced rows of other hosts' sessions, personal Forum spaces, posts, and relations, saved `note` writings (decision 2200), and `library` reading chunks (decision 2300). Attributed Field memory `observation` and `claim` records (decision 1309) and shared spaces (decision 1311) stay out of `search.db`; Field memory is queried through a dedicated lineage-checked `field.memory.search` path so historical cutoffs, project scope, and full witness lineage are rechecked on every read. Every document id names the host the row came from, so the same row has the same id on every device and results from several devices merge without a lookup.

The index is never synced and never repaired. `vapor search reindex` deletes it and builds it again from local trails and synced rows, and a corrupt file is rebuilt the same way.

## Alternatives

- Index tables inside `trail.db` and `vapor.db` separately and merge at query time. That needs two schemas, two full-text vocabularies, and one rank fused across files.
- Put the whole index in `vapor.db`. That ties a large, rebuildable index to the store that syncs and that migrations protect.
- Let Forum's record engine index trails as declared records. That makes Forum a store of trail data, which decision 0701 rejects.

## Consequences

- Each host gains a third SQLite file.
- A fresh host has an empty index until the indexer has walked its trails and synced rows, newest first.
- Deleting `search.db` is always safe: nothing in it is a source of truth.
- Forum's old index tables in `vapor.db` stop receiving writes and stay in place.
