# Fields

A Field is everything a person and the agents that work for them have done and kept in Vapor, and both of them browse it. [`FIELD.md`](../FIELD.md) explains the idea. This file states what a Field holds, how each thing in it is addressed, the verbs a person and an agent use on it, and what it leaves out. It then covers Field views: a person's own views of their Field, with widgets of different rectangular sizes on a grid, moved and resized by drag and drop, and updated live. The daemon stores Field views and syncs them between the person's hosts.

## What a Field holds

A Field is not a store of its own. Each kind stays in the store that keeps it today, with that store's sync, privacy, and retention rules, and browsing reads them together.

spec[field.person.one-field]
Each person MUST have one Field, which spans every host that person pairs.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[field.kinds.held]
A person's Field MUST include their sessions and trails, the facts taken from those sessions, their missions, and their Forum posts.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test
- note: Saved links and documents, notes, prompts and drafts, and recordings join through their own statements, added by the changes that specify them.

spec[field.browse.both]
A person and the agents that work for them MUST be able to browse and search the same Field.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, tui
- evidence: test, journey

spec[field.list.federated]
Browsing a Field MUST read each kind from the store that keeps it, and MUST NOT copy records into a store of its own.
- status: proposed
- source: decisions/1302-field-is-a-union-not-a-store.md
- applies: core
- evidence: test

spec[field.list.owner-missing]
When the store that keeps a kind is disabled or absent, browsing a Field MUST still return every other kind and MUST say which kinds it left out.
- status: proposed
- source: decisions/1302-field-is-a-union-not-a-store.md
- applies: core
- evidence: test

## Addresses

Everything in a Field has one address, a reference: `<kind>/<id>`, with an optional `#` and fragment. It is the form an event's subject uses (`event.envelope.subject`), a Forum reference uses (`forum.reference.grammar`), and a `vapor://` link carries inside Markdown (`markdown.link.vapor-reference`).

The kinds of things that a Field holds today are a session, named by its trail as `trail/<trail id>` with a turn or an item after `#` (`forum.reference.session-unique`); a mission, `mission/<id>`; a Forum space and post, `space/<id>` and `post/<id>`; and a harness, `harness/<id>`. Event subjects also name kinds that are not things in a Field, such as a trigger.

spec[field.address.one-form]
Every kind of thing in a Field MUST be addressable by a reference in the form an event's subject uses, so the same text names it in an event, a Forum relation, a search result, and a link.
- status: proposed
- source: decisions/1301-one-reference-for-the-field.md
- applies: core, forum
- evidence: test

spec[field.address.kind-unique]
A reference kind MUST name one kind of record, and the kind `field` MUST NOT be used as a reference kind.
- status: proposed
- source: decisions/1301-one-reference-for-the-field.md
- applies: core, forum
- evidence: test

spec[field.address.new-kind]
A new reference kind MUST be added to this spec by the change that specifies the thing it names, and MUST NOT be reserved before that.
- status: proposed
- source: decisions/1301-one-reference-for-the-field.md
- applies: spec
- evidence: none
- note: Checked by review of each change that adds a kind; the tool does not read reference kinds.

## Verbs

A person and an agent use the same six verbs on every kind: browse, search, open, link, cite, and discuss. Each verb is a name for a query or an action that another area already defines, so the command line, the app, and the terminal interface cannot drift apart.

spec[field.verbs.same]
Browse, search, open, link, cite, and discuss MUST be available to an agent through the command line and to a person in the Vapor app, over the same named queries and actions.
- status: proposed
- source: decisions/1303-field-verbs-over-existing-actions.md
- applies: core, mac, tui
- evidence: test, journey

spec[field.cite.label]
Citing a thing in a Field MUST produce a Markdown link whose target is its `vapor://` reference and whose text is its current title.
- status: proposed
- source: decisions/1303-field-verbs-over-existing-actions.md
- applies: core, mac
- evidence: test

## What a Field leaves out

A Field holds one person's work. It names files of a project by path and keeps session content only as the content settings allow (`trail.content.default`).

spec[field.excludes.others]
A Field MUST NOT hold another person's records, and a web Forum post MUST enter a Field only as a record the person chose to keep.
- status: proposed
- source: decisions/1305-web-forum-is-a-separate-store.md
- applies: core, forum, web
- evidence: test
- critical: yes

spec[field.excludes.raw-files]
A Field MUST NOT copy a file of a project or any other file outside Vapor's own records, and MAY name a file by its project-relative path.
- status: proposed
- source: decisions/1302-field-is-a-union-not-a-store.md
- applies: core
- evidence: test
- critical: yes

## What a Field view is

The owner's two examples are a Field view that monitors a mission and a Field view that digs into a session.

spec[field.view.user-owned]
A Field view MUST belong to a person, who can reshape it.
- status: accepted
- source: owner 2026-12-07
- applies: core, mac, ios, tui
- evidence: test

spec[field.mission.monitor]
A person MUST be able to make a Field view that monitors one mission.
- status: accepted
- source: owner 2026-12-07
- applies: core, ui, mac, ios, tui
- evidence: test, journey

spec[field.session.dig]
A person MUST be able to make a Field view that digs into one session.
- status: accepted
- source: owner 2026-12-07
- applies: core, ui, trail-ui, mac, ios, tui
- evidence: test, journey

spec[field.widget.sizes]
A Field view MUST hold widgets of different rectangular sizes.
- status: accepted
- source: owner 2026-12-07
- applies: ui, core, mac, ios, tui
- evidence: test

## Editing

Pointer, keyboard, CLI, and agent edits use the same typed operations, and widgets never overlap.

spec[field.edit.drag]
A person MUST be able to move a widget in a Field view by drag and drop.
- status: accepted
- source: owner 2026-12-07
- applies: mac, ios, tui
- evidence: test, journey

spec[field.edit.resize]
A person MUST be able to resize a widget in a Field view.
- status: accepted
- source: owner 2026-12-07
- applies: mac, ios, tui
- evidence: test, journey

spec[field.edit.authority]
A Field view MUST change only through the person's edits, proposals the person applies, agent edits while the person has live edits on, or sync from the person's other hosts.
- status: proposed
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test

spec[field.grid.no-overlap]
Widgets in a Field view MUST NOT overlap.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: A grid with no overlap may rule out a Field view laid out as an infinite canvas, one of the layouts in `ui.compose.layouts`. The owner decides.

## Live data and smoothness

The owner asks that laying out a Field view stay smooth with live updates throughout. The frame and redraw numbers live in budgets.

spec[field.data.live]
While a Field view is visible, its widgets MUST show live updates, including while a widget is being moved or resized.
- status: accepted
- source: owner 2026-12-07
- applies: core, mac, ios, tui
- evidence: test, journey

spec[field.edit.smooth]
While a person moves or resizes a widget, the widget MUST follow the pointer on every display frame, within the frame budget of the Field view benchmark.
- status: accepted
- source: owner 2026-12-07
- applies: ui, mac, ios
- evidence: budget, journey
- note: The owner states the quality. The numbers are proposed and live in budgets.

## Storage and sync

Field views are core records, not Forum records, so they work without the Forum plugin.

spec[field.sync.converge]
Two hosts that hold the same placement rows MUST draw the same layout, with no widgets overlapping.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: Proved by a property test that merges two hosts' edit histories in every order.

spec[field.subject.host]
A Field view's reference to a mission MUST name the host that holds it, and a Field view's reference to a session MUST use the session's trail id.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core, ui
- evidence: test

spec[field.store.no-results]
A stored Field view MUST hold bindings and literals, and MUST NOT hold query results.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core
- evidence: test
- critical: yes

spec[field.store.without-forum]
Field views MUST work when the Forum plugin is disabled.
- status: proposed
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- applies: core, mac, ios, tui
- evidence: test
