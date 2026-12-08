# Fields

A Field is a person's own view on Vapor state: widgets of different rectangular sizes on a grid, moved and resized by drag and drop, and updated live. The daemon stores Fields and syncs them between the person's hosts.

## What a Field is

The owner's two examples are a Field that monitors a mission and a Field that digs into a session.

spec[field.view.user-owned]
A Field MUST belong to a person, who can reshape it.
- status: accepted
- source: owner 2026-12-07
- applies: core, mac, ios, tui
- evidence: test

spec[field.mission.monitor]
A person MUST be able to make a Field that monitors one mission.
- status: accepted
- source: owner 2026-12-07
- applies: core, ui, mac, ios, tui
- evidence: test, journey

spec[field.session.dig]
A person MUST be able to make a Field that digs into one session.
- status: accepted
- source: owner 2026-12-07
- applies: core, ui, trail-ui, mac, ios, tui
- evidence: test, journey

spec[field.widget.sizes]
A Field MUST hold widgets of different rectangular sizes.
- status: accepted
- source: owner 2026-12-07
- applies: ui, core, mac, ios, tui
- evidence: test

## Editing

Pointer, keyboard, CLI, and agent edits use the same typed operations, and widgets never overlap.

spec[field.edit.drag]
A person MUST be able to move a widget in a Field by drag and drop.
- status: accepted
- source: owner 2026-12-07
- applies: mac, ios, tui
- evidence: test, journey

spec[field.edit.resize]
A person MUST be able to resize a widget in a Field.
- status: accepted
- source: owner 2026-12-07
- applies: mac, ios, tui
- evidence: test, journey

spec[field.edit.authority]
A Field MUST change only through the person's edits, proposals the person applies, agent edits while the person has live edits on, or sync from the person's other hosts.
- status: proposed
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test

spec[field.grid.no-overlap]
Widgets in a Field MUST NOT overlap.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: A grid with no overlap may rule out a Field laid out as an infinite canvas, one of the layouts in `ui.compose.layouts`. The owner decides.

## Live data and smoothness

The owner asks that laying out a Field stay smooth with live updates throughout. The frame and redraw numbers live in budgets.

spec[field.data.live]
While a Field is visible, its widgets MUST show live updates, including while a widget is being moved or resized.
- status: accepted
- source: owner 2026-12-07
- applies: core, mac, ios, tui
- evidence: test, journey

spec[field.edit.smooth]
While a person moves or resizes a widget, the widget MUST follow the pointer on every display frame, within the frame budget of the Field benchmark.
- status: accepted
- source: owner 2026-12-07
- applies: ui, mac, ios
- evidence: budget, journey
- note: The owner states the quality. The numbers are proposed and live in budgets.

## Storage and sync

Fields are core records, not Forum records, so they work without the Forum plugin.

spec[field.sync.converge]
Two hosts that hold the same placement rows MUST draw the same layout, with no widgets overlapping.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: Proved by a property test that merges two hosts' edit histories in every order.

spec[field.subject.host]
A Field's reference to a mission MUST name the host that holds it, and a Field's reference to a session MUST use the session's trail id.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core, ui
- evidence: test

spec[field.store.no-results]
A stored Field MUST hold bindings and literals, and MUST NOT hold query results.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core
- evidence: test
- critical: yes

spec[field.store.without-forum]
Fields MUST work when the Forum plugin is disabled.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core, mac, ios, tui
- evidence: test
