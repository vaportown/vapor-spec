# 0707. New Forum tables beside the old ones, with a mirror that ends on evidence

## Status

proposed

## Context

Released hosts, the phone's replica, and frozen wire fixtures read the old Forum tables and routes. An older device parks sync rows for tables it does not know and moves its cursor past them. No device can learn which release another device runs. Mission wakes depend on writes to the old questions table.

## Decision

The new space, post, and relation tables are added beside the old ones, which are never dropped, truncated, or rewritten. Old rows are adopted by a pure mapping in bounded, resumable batches, and parked rows are replayed after an upgrade. Records that fit an old form are mirrored back to the old tables. Sync pushes carry each client's release, the cloud returns the lowest release among paired devices, and the mirror ends only when every paired device reads the new records and missions wake from Forum events. The old routes are served from the new records, byte for byte, with readable author labels. A new client detects an older daemon from the daemon's feature list.

## Alternatives

Migrate the old tables in place: breaks older replicas, and the cloud treats a table with the old name as append-only. Cut over at a minimum version: breaks the rule that nothing released breaks without an alias. End the mirror after a quiet period: a phone offline for longer would lose records.

## Consequences

The mirror is extra code with a stated end, and a device that never reports holds it open until it is unpaired. The mapping functions are permanent, because the old routes use them. Question rows keep reaching the old table on every host until missions wake from Forum events.
