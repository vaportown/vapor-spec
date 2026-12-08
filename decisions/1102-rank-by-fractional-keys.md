# 1102. Grid order uses fractional keys

## Status

proposed

## Context

The person's grid order (decision 1101) must reach their other devices and survive two devices moving cells at the same time. Pin, archive, and the person's own title for a session are small marks of the same kind, kept per session or mission.

## Decision

Each moved session or mission stores a fractional index key: a base-62 string that sorts between the keys of its neighbours. The daemon computes the key from the neighbours the person dropped it between, so no surface invents keys. A move writes only the moved row. When two rows end up with equal keys, they sort by their subject id, so every device shows the same order.

Pin, archive (decision 1103), the person's title, and the key live in one record per subject. Each field merges on its own, so a pin on one device and a rename on another both survive.

## Alternatives

- An ordered list in one row. Every move rewrites the whole list, and two devices' moves conflict as a whole.
- Integer positions. A move rewrites every row after it.
- A sequence CRDT (a data type that merges concurrent list edits). It is correct, but heavy for a list a person reorders by hand.

## Consequences

- Keys grow slowly when the person moves cells into the same gap many times. A key longer than 64 characters is rewritten once, as one more move.
- The marks record is the shape that syncs to the person's other devices.
