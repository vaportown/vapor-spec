# 0507. Fields are core records on a packed grid

## Status

superseded by 0513

## Context

The owner introduces the Field while describing Forum: widgets of different rectangular sizes, drag and drop, resize, and live updates. Forum is a plugin that a person can disable. A person's hosts sync records field by field with hybrid logical clocks, and two hosts can move the same widget at once. Missions and their journals live on the host that runs them.

## Decision

Each Field view is a `ViewDescription` (`ui.view.document+3`) stored in the core store and split into rows that sync through generic entity sync. A widget's placement is one atomic value, so a merge never mixes two hosts' coordinates. A Field view holds zero or more named query bindings and literals and never query results.

The three shape-record kinds (`space`, `post` typed by `shape`, and `relation`) form the core Field shape-record store in Rust (`vapor-store` and `vapor-app-core`). Because shape-record storage and Field view storage both live in core rather than inside an optional plugin engine, Field views and local apps work even when `@vapor/forum`'s UI data package is disabled (`field.store.without-forum`, decision 1808).

In the default `grid` layout mode (decision 0512), a Field view is a grid per size class, with rectangles in grid units and no overlap. One push-then-pack rule settles every edit, and one fixed normalization turns any set of merged placement rows into one layout, ordered by clock, host, and element id. Every host computes it on read and none writes it back. Both rules exist in Rust and Swift and are held equal by shared test vectors.

A reference to a mission names its host, and a reference to a session uses `trail/<id>`. Templates live in `vapor-ui` and include `@vapor/forum`'s contributed widgets only when that package is enabled.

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
