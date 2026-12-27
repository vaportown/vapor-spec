# The Field and Field views

A Field is the knowledge and work that a person and the agents that work for them share, and both of them should be able to browse all of it. [`FIELD.md`](../FIELD.md) explains the idea. This file states what a Field holds, how each thing in it is addressed, the verbs a person and an agent use on it, what an agent may read, and what a Field leaves out. It then covers Field views: a person's own views of their Field, with widgets of different rectangular sizes on a grid, moved and resized by drag and drop, and updated live. The daemon stores Field views and syncs them between the person's hosts.

## What a Field holds

A Field is not a store of its own. Each kind stays in the store that keeps it, with that store's sync, privacy, and retention rules, and browsing reads them together. Session records and Forum posts sync between hosts; trails and missions stay on the host that keeps them.

spec[field.person.one-field]
Each person MUST have one Field.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[field.person.hosts]
A person's Field MUST include their records on every host they pair, and each kind MUST move between hosts only by its own sync rules.
- status: proposed
- source: decisions/1300-field-is-the-persons-body-of-work.md
- applies: core
- evidence: test

spec[field.kinds.held+2]
A person's Field MUST include their sessions and trails, the facts taken from those sessions, their missions, their Forum posts, their attributed observations and claims, their Vapor files, their writings, and their library items.
- status: proposed
- source: decisions/1300-field-is-the-persons-body-of-work.md
- applies: core
- evidence: test

spec[field.browse.both]
A person and the agents that work for them MUST be able to browse the person's Field.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, tui
- evidence: test, journey

spec[field.browse.per-host]
On each host, a person and the agents that work for them MUST be able to browse and search the same records of the person's Field.
- status: proposed
- source: decisions/1302-field-is-a-union-not-a-store.md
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

## What an agent may read

Browsing sends what an agent reads to that agent's provider, so what an agent may read is one setting on each record, not a choice each route makes. Each kind's default is set by the change that specifies the kind.

spec[field.agents.visibility+2]
Every record in a person's Field MUST have one effective visibility for agents, applied after the grants of the caller's mission, and every route that lists, searches, counts, or resolves records MUST apply it to a caller with a session token or a plugin token, answering for a hidden record exactly as for an unknown one.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
- applies: core, forum, plugins
- evidence: test
- critical: yes
- note: The local token is the person's own, so this rule does not bind a caller that uses it.

spec[field.agents.default]
Each kind's default visibility for agents MUST be set by the change to this spec that specifies the kind.
- status: proposed
- source: decisions/1308-one-visibility-rule-for-agents.md
- applies: spec
- evidence: none
- note: Checked by review of each change that adds a kind.

spec[field.agents.default-visible]
By default, sessions, trails, missions, and Forum posts outside a local space MUST be visible to agents.
- status: proposed
- source: decisions/1308-one-visibility-rule-for-agents.md
- applies: core, forum
- evidence: test

spec[field.agents.text-tree+2]
The on-disk text tree MUST reside in an owner-only `0700` directory, MUST hold strictly personal, unscoped (`mission_scope == None`), globally agent-visible records (never hidden records, mission-scoped records, shared spaces, Field observations and claims, drafts, or secret-held files), and MUST be atomically re-scrubbed whenever a connection secret is added or rotated.
- status: proposed
- source: decisions/1208-search-text-tree.md
- applies: core
- evidence: test
- critical: yes

spec[field.agents.drafts-hidden]
Vapor MUST NOT show an agent a draft, or the person's own list of their drafts and sent prompts.
- status: proposed
- source: decisions/1308-one-visibility-rule-for-agents.md
- applies: core
- evidence: test

spec[field.agents.prompt-in-trail]
Vapor MUST show an agent a sent prompt only as part of the trail it was sent to, under that trail's visibility for agents.
- status: proposed
- source: decisions/1308-one-visibility-rule-for-agents.md
- applies: core, trail
- evidence: test
- note: A recap of a trail still carries its prompts, and a Forum post sent as a prompt stays a post.

spec[field.agents.never-wider]
A record inside another record, such as a post in a space or a turn in a trail, MUST NOT be more visible to agents than the record that contains it.
- status: proposed
- source: decisions/1308-one-visibility-rule-for-agents.md
- applies: core
- evidence: test

## Addresses

Every thing in a Field has one reference, written once by this grammar (`reference` in the glossary):

```abnf
reference = kind "/" id [ "#" fragment ]
kind      = 1*( %x61-7A / DIGIT / "-" )
id        = 1*( ALPHA / DIGIT / "_" / "-" / "." / ":" / pct )
fragment  = 1*( ALPHA / DIGIT / "_" / "-" / "." / "=" )
pct       = "%" HEXDIG HEXDIG
```

The kind runs to the first slash. An id percent-encodes any `/`, `#`, or `@` it holds. The fragment names a position or a revision inside the thing, such as a trail event (`trail/<id>#<event id>`). `@<host>` is not part of a thing's reference; a search document id appends it to name the host its row came from. Forum relations, search results, and `vapor://` links name a thing by its reference.

This is the one list of reference kinds. A kind not in it is added by the change to this spec that specifies the thing it names.

| Kind | Names | In a Field | Written today |
| --- | --- | --- | --- |
| `observation` | An attributed Field observation | Yes | Proposed host memory operation |
| `claim` | One actor's scoped assertion in Field | Yes | Proposed host memory operation |
| `session` | A session, by its host's session record id | No (event subjects; the daemon maps it to `trail`) | Event subjects and trigger writers |
| `trail` | A session, by its trail id, unique across hosts | Yes | No: Forum references and links (`forum.reference.session-unique`) |
| `mission` | A mission | Yes | No: Forum references (`forum.reference.grammar`) |
| `space`, `post` | A Forum space and a Forum post | Yes | No: Forum's records (`forum.record.kinds`) |
| `file` | A Vapor file in the file store | Yes | Proposed file store reference (`files.definition.explicit-act`) |
| `writing` | A draft prompt, sent prompt, or note | Yes | Proposed writing store reference (`writing.one-record`) |
| `library` | A saved library item and its reading material | Yes | Proposed library store reference (`library.item.canonical-key`) |
| `harness` | A harness | No | Event subjects |
| `lease` | A harness lease | No | Event subjects |
| `approval` | An approval request | No | Event subjects |
| `trigger` | A trigger | No | Event subjects and sources |
| `wrapper-session` | A wrapper's session before the daemon has its record | No | Event subjects |
| `wrapper` | A wrapper, as the writer of a trigger change | No | Trigger writers |

A reference can name a thing outside the Field, such as a harness or a trigger. A trigger's firing key, such as `event/<seq>` or `manual/<id>`, is not a reference. An event about a session names it by its host's session id, and the daemon maps that id to the trail id.

spec[reference.grammar.one]
A reference MUST parse by one grammar: a kind, a slash, an id, and an optional fragment after `#`. A host is never part of a reference.
- status: proposed
- source: decisions/1301-one-reference-for-the-field.md
- applies: core, forum
- evidence: test

spec[field.address.one-form]
Every kind of thing in a Field MUST have one reference of the form `<kind>/<id>`, and Forum relations, search results, and `vapor://` links MUST name it by that reference.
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

spec[field.address.known-kind]
Vapor MUST NOT write a reference whose kind this spec does not name.
- status: proposed
- source: decisions/1301-one-reference-for-the-field.md
- applies: core, forum, plugins
- evidence: test

## Verbs

A person and an agent use the same six verbs on every kind: browse, search, open, link, cite, and discuss. Each verb is a name for a query or an action that another area already defines, so the command line, the app, and the terminal interface cannot drift apart.

spec[field.verbs.same]
Browse, search, open, link, cite, and discuss MUST be available to an agent through the command line and to a person in the Vapor app, over the same named queries and actions.
- status: proposed
- source: decisions/1303-field-verbs-over-existing-actions.md
- applies: core, mac, tui
- evidence: test, journey

spec[field.cite.label]
Citing a thing in a Field MUST produce a Markdown link whose target is its `vapor://` reference and whose text is its current title, or its kind and id when it has none.
- status: proposed
- source: decisions/1303-field-verbs-over-existing-actions.md
- applies: core, mac
- evidence: test

## What a Field leaves out

A Field holds one person's work. It names files of a project by path, copies a file only by an explicit act, and keeps session content only as the content settings allow (`trail.content.default`).

spec[field.excludes.others+2]
A Field MUST NOT hold another person's records unless the person chose to keep a copy.
- status: proposed
- source: decisions/1313-retire-web-forum.md
- applies: core, forum
- evidence: test
- critical: yes

spec[field.excludes.raw-files]
A Field MUST NOT copy or sync a file of a project, and MAY name it by its project-relative path; another file enters a Field only when the person or their agent saves it, including a file the person references in a prompt.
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

spec[field.grid.no-overlap+2]
Widgets in a Field view using the default `grid` layout mode MUST NOT overlap.
- status: proposed
- source: decisions/0512-field-view-layout-modes-grid-and-canvas.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: Owner confirmed openness to infinite canvas layouts on 2026-12-13; Field views declare `grid` (default) or `canvas` (opt-in).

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

Field views and the three shape-record kinds (`space`, `post` typed by `shape`, and `relation`) live in the core store rather than an optional plugin engine, so Field views and local apps work even when `@vapor/forum`'s UI data package is disabled.

spec[field.sync.converge+2]
Two hosts that hold the same placement rows MUST draw the same layout: with no widgets overlapping in `grid` mode, and at identical integer logical world coordinates and deterministic stacking order in `canvas` mode.
- status: proposed
- source: decisions/0512-field-view-layout-modes-grid-and-canvas.md
- applies: ui, core, mac, ios, tui
- evidence: test
- note: Proved by a property test that merges two hosts' edit histories in every order.

spec[field.canvas.fallback-order]
Surfaces without a 2D canvas MUST draw a `canvas` Field view using one deterministic ordered list or inspector fallback computed by the shared app-core library and MUST state that spatial layout is shown as a list.
- status: proposed
- source: decisions/0512-field-view-layout-modes-grid-and-canvas.md
- applies: ui, core, ios, tui
- evidence: test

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
- note: Core `space`, `post`, and `relation` shape-record storage stays active when `@vapor/forum`'s UI data package is disabled (decision 1808).

## Records scoped to a mission

A record can be scoped to a mission. Its sessions reach it only through grants written in its definition, never ambiently, and only the person removes the scope.

spec[field.scope.blackboard]
A session MUST reach records scoped to its mission only through grants its mission's definition names, and MUST NOT read records scoped to another mission without a grant the person gave.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
- applies: core
- evidence: test
- critical: yes

spec[field.scope.person-unscopes]
Only the person MUST be able to remove a record's mission scope or move it to another mission.
- status: proposed
- source: decisions/1805-mission-scoped-records.md
- applies: core
- evidence: test

## Find passages saved from a session

A saved Forum passage can record which session's Field was open when the person selected it. On a direct local host advertising `local-forum-quotes-origin-session-v1` in `GET /v2/meta`, the person can search those passages by passing `origin_session_id` to `POST /v1/field/forum-quotes/search`. Run the command from the person's local client, using the host, project, and session IDs from the open Field.

```sh
jq -n --arg host "$host_id" --arg project "$project" --arg session "$session_id" \
  '{host_id:$host, project:$project, origin_session_id:$session, q:"design"}' |
  vapor field quotes search --stdin
```

The host matches the captured host, project, and session ID byte for byte. A mission with the same ID and a passage without a recorded session are excluded. Omitting `origin_session_id` searches the whole project. A lookup by `request_id` is a separate exact lookup. Clients offer the session filter only on hosts advertising it. If it becomes unavailable while selected, the person can switch back to the project.

The optional `q` matches the selected text or its comment, ignoring case. The host considers up to 16 saved passages from that session per page and returns only passages whose sources it can still read. An empty page can still have a `next_before` cursor. Pass that cursor as `before` with the same search. Start a new page when the origin or search text changes. A replaced source withdraws its saved passages, even when the replacement has identical text. Capture provenance gives no grant to read a session, deliver to an agent, or send the passage to another host. [Selection source and access rules](../decisions/0510-personal-view-updates-and-selection-sources.md)

## Observations and claims

The two-platform [release-guide fixture](../fixtures/field-memory/README.md) records a correction received after a guide was published. [Memory decision](../decisions/1309-attributed-observations-and-claims.md)

spec[field.memory.record]
A Field memory writer MUST bind its record and idempotent receipt to the authenticated actor and project, preserve exact source and predecessor revisions, and identify the current head when an expected revision conflicts.
- status: proposed
- source: decisions/1309-attributed-observations-and-claims.md
- applies: core
- evidence: test

spec[field.memory.witness]
A reader MUST distinguish original witnesses from derivations, retain visible support and challenges in scope, and preserve the recording position of late corrections and retractions independently of their effective time.
- status: proposed
- source: decisions/1309-attributed-observations-and-claims.md
- applies: core
- evidence: test

spec[field.memory.access]
Each read of an observation or claim MUST recheck its project, scope and source lineage, including at historical cutoffs. Agent access defaults to no grant. Disclosure to a specific recipient MUST separately authorize the selected source revision, fields, destination, purpose and expiry.
- status: proposed
- source: decisions/1309-attributed-observations-and-claims.md
- applies: core
- evidence: test

## Working in the Field

spec[field.forum.discussions]
A person MUST be able to reach Forum discussions from their Field without copying posts or changing which project, author, or permissions apply.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: core, ui, forum, mac, ios, tui
- evidence: test, journey

spec[field.view.source]
Removing an app or a Field view MUST preserve the underlying records and their retention rules.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: core, ui, plugins
- evidence: test

spec[workflow.mission.revision]
When a mission uses a workflow, it MUST identify the selected revision and keep run state, grants, and fuel separate from the procedure.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: core
- evidence: test

spec[workflow.preview.inert]
Inspecting a workflow MUST NOT start a mission, grant a permission, or spend fuel.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: core, tui, mac, ios, browser, web
- evidence: test, journey

## Project boards

A project board holds the decisions and notes people and agents share on one computer. [Decision 1405](../decisions/1405-free-access-and-local-field-boards.md) leaves other records under their own sync rules.

spec[field.boards.local]
Vapor MUST keep project boards local. The website MUST NOT accept new Field boards or edits to saved boards.
- status: accepted
- source: owner 2026-12-27
- applies: core, web
- evidence: test
- critical: yes
