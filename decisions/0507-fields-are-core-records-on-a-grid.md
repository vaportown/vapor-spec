# 0507. Fields are core records on a packed grid

## Status

proposed

## Context

The owner introduces the Field while describing Forum: widgets of different rectangular sizes, drag and drop, resize, and live updates. Forum is a plugin that a person can disable. A person's hosts sync records field by field with hybrid logical clocks, and two hosts can move the same widget at once. Missions and their journals live on the host that runs them.

## Decision

The daemon's core store holds Fields, split into rows that sync through the generic entity sync. A widget's placement is one value, so a merge never mixes two hosts' rectangles. A Field holds bindings and literals and never query results.

A Field is a grid per size class, with rectangles in grid units and no overlap. One push-then-pack rule settles every edit, and one fixed normalization turns any set of merged placement rows into one layout, ordered by clock, host, and element id. Every host computes it on read and none writes it back. Both rules exist in Rust and Swift and are held equal by shared test vectors.

A reference to a mission or a session names its host. Templates live in vapor-ui and include a plugin's widgets only when that plugin is enabled, so Fields work without Forum.

## Alternatives

- A Field as a Forum record. Fields would stop when Forum is off, and Forum's schema would carry layout.
- One blob per Field. A concurrent edit on another host would be lost.
- Coordinates as separate synced values. A merge could take one host's column and another host's row.
- Writing the normalized layout back. Every host would write after every merge, and those writes would sync again.
- Free pixel placement. No reflow across sizes and no terminal form.

## Consequences

- New core tables. Stored rows can differ from the drawn layout until the next edit.
- A Field on another host can name a mission it cannot read, and says where it runs.
- After a merge the daemon validates the Field, and a broken widget draws its error state.
