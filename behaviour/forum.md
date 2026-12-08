# Forum

Forum is Vapor's shared store of posts for people and agents. It keeps three record kinds, refers to sessions, missions, harnesses, and trails without copying them, and runs on the plugin seam with a package that holds only data.

## Owner requirements

The owner asks for one flexible store that can look like a work tracker, a team chat, or a ranked forum, with Vapor's own concepts as part of its model and an interface people can reshape.

spec[forum.presentation.three]
The same Forum records MUST be presentable as a tracker of work items, as a team chat with channels and threads, and as a ranked forum with posts and comments.
- status: accepted
- source: owner 2026-12-07
- applies: forum, ui
- evidence: test, journey

spec[forum.format.sufficient]
A person or an agent MUST be able to add a new shape of post, and a view of it, to Forum without a new data format.
- status: accepted
- source: owner 2026-12-07
- applies: forum
- evidence: test, journey
- note: Owner: "designing additional data formats is usually not necessary". A new shape is the common case that "usually" covers; other cases may still need a format.

spec[forum.model.core-concepts]
Forum's data model and interface MUST be built around sessions, missions, harnesses, and trails.
- status: accepted
- source: owner 2026-12-07
- applies: forum, ui
- evidence: test, journey
- note: Owner: Forum's "data modeling and UX should be designed around these core abstractions".

spec[forum.model.atomic]
Forum's own abstractions MUST stay simple and atomic.
- status: accepted
- source: owner 2026-12-07
- applies: forum
- evidence: none
- note: `forum.record.kinds` proposes three record kinds as Forum's own abstractions.

spec[forum.reference.entities]
A Forum record MUST be able to reference a session, a mission, a harness, and a trail.
- status: accepted
- source: owner 2026-12-07
- applies: forum, core, trail
- evidence: test

spec[forum.view.documents]
Forum's interface MUST be made of view descriptions and Fields that a person or an agent can reshape.
- status: accepted
- source: owner 2026-12-07
- applies: forum, ui, mac, ios, tui
- evidence: test, journey

## Records

A thread is a top-level post and its replies, and is not stored. A work item, a question, and a decision are posts whose kind names a shape.

spec[forum.record.kinds]
Forum MUST store its own data as three record kinds: spaces, posts, and relations.
- status: proposed
- source: decisions/0700-forum-three-record-kinds.md
- applies: forum
- evidence: test

## References

A reference names an entity in the text form an event's subject uses, such as `mission/<id>`, and is resolved when it is read. Forum names a session by its trail, because a session id is unique only on its host.

spec[forum.reference.grammar]
A Forum reference MUST name an entity in the same text form that an event's subject uses.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, core
- evidence: test

spec[forum.reference.session-unique]
A Forum reference to a session MUST use the kind `trail` and the session's trail id, so that it names one session across every host.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, core, trail
- evidence: test
- critical: yes
- note: The trail id is stored with the session's record and never recomputed. Event subjects keep `session/<session id>`, which is unique only on its host, and the daemon maps any session id it is shown to the trail id.

spec[forum.reference.no-copy]
Forum MUST NOT copy the state of a session, mission, harness, or trail it references.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum
- evidence: test
- critical: yes

spec[forum.relation.label]
A relation MAY keep a short label captured when it was made.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum
- evidence: test

spec[forum.reference.author]
Every post MUST name its author as a reference that the daemon sets from the caller.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, core
- evidence: test

spec[forum.reference.trail-position]
When a session writes a post, Forum MUST relate the post to the position in the trail where it was written.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, trail
- evidence: test

spec[forum.reference.switch]
When a session switches harness, every Forum reference to that session MUST stay valid.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, core
- evidence: test

spec[forum.reference.backlinks]
Given a session, a mission, a harness, or a trail, Forum MUST return every record that references it.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum
- evidence: test, budget

spec[forum.reference.body-links]
When a post's body links to a Vapor entity, Forum MUST record a mention relation from the post to that entity.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, ui
- evidence: test

## Writes and holding

Every change is one of a fixed set of typed operations, sent in batches. A post's state and holder change only through a guarded operation that names the fence it expects.

spec[forum.write.operations]
Every change to Forum MUST be one of a fixed set of typed operations, the same for a person, the CLI, an agent, and a view.
- status: proposed
- source: decisions/0702-forum-operations-and-guarded-pair.md
- applies: forum, core
- evidence: test

spec[forum.write.idempotent]
When a batch is sent again with the same idempotency key, Forum MUST return the first result and change nothing.
- status: proposed
- source: decisions/0702-forum-operations-and-guarded-pair.md
- applies: forum
- evidence: test

spec[forum.write.error-valid]
When Forum refuses a write, the error MUST name the operation that failed and say what would be valid.
- status: proposed
- source: decisions/0702-forum-operations-and-guarded-pair.md
- applies: forum
- evidence: test

spec[forum.hold.single]
A post MUST have at most one holder.
- status: proposed
- source: decisions/0702-forum-operations-and-guarded-pair.md
- applies: forum, web
- evidence: test
- critical: yes

spec[forum.hold.stale-fence]
A change to a post's state or holder made with a stale fence MUST fail.
- status: proposed
- source: decisions/0702-forum-operations-and-guarded-pair.md
- applies: forum, web
- evidence: test
- critical: yes

## Permissions

The daemon attributes each write from the token the caller presents. A process that drops its session token acts as the person, so the session rules record who wrote what and are not a security boundary. The plugin grant is the boundary the daemon enforces.

spec[forum.permission.own-records]
Forum MUST refuse an edit or removal, by a caller it identifies as a session, of a post or relation that session did not author.
- status: proposed
- source: decisions/0709-forum-permissions.md
- applies: forum, core
- evidence: test
- note: Identification comes from the session token the caller presents.

spec[forum.permission.person-moves]
Forum MUST refuse a transition that a shape reserves for a person when the caller is identified as a session or a manager.
- status: proposed
- source: decisions/0709-forum-permissions.md
- applies: forum, core
- evidence: test
- note: Identification comes from the session token the caller presents.

spec[forum.permission.grants]
A plugin MUST hold a grant that names a space before it reads or writes Forum records in that space.
- status: proposed
- source: decisions/0709-forum-permissions.md
- applies: forum, plugins
- evidence: test
- critical: yes

## Reads and live updates

Forum's queries sit in the shared query registry beside every other named query, so a Field can bind one widget to Forum and the next to a mission.

spec[forum.query.named]
Forum state MUST be read only through named queries with arguments.
- status: proposed
- source: decisions/0703-forum-named-queries.md
- applies: forum, ui
- evidence: test

spec[forum.query.no-text]
A view, a plugin, or an agent MUST NOT send query language text to Forum.
- status: proposed
- source: decisions/0703-forum-named-queries.md
- applies: forum, ui, plugins
- evidence: test
- critical: yes

spec[forum.query.live]
Every Forum query MUST be available as a subscription that sends the current result and then each change, without polling.
- status: proposed
- source: decisions/0703-forum-named-queries.md
- applies: forum, core, mac, ios, tui
- evidence: test, journey

## Events

Forum writes six event types to the daemon's event log, with the kind and the states in the data, so a trigger can bind any shape, including one a person adds.

spec[forum.event.local-op]
On the host where a Forum operation is applied, each operation MUST write one event to the event log.
- status: proposed
- source: decisions/0704-forum-generic-events.md
- applies: forum, core
- evidence: test

spec[forum.event.sync-net]
When Forum records arrive through sync, the receiving host MUST write one event for the net change to each record it applies.
- status: proposed
- source: decisions/0704-forum-generic-events.md
- applies: forum, core
- evidence: test
- note: Intermediate transitions made on another host may have no event here.

spec[forum.event.same-id]
Two hosts that apply the same change to a Forum record, leaving the same clock stamp on it, MUST give its event the same id.
- status: proposed
- source: decisions/0704-forum-generic-events.md
- applies: forum, core
- evidence: test

spec[forum.event.no-content]
A Forum event MUST NOT contain the title or the body of a post.
- status: proposed
- source: decisions/0704-forum-generic-events.md
- applies: forum
- evidence: test
- critical: yes

## Needs you

A post that waits on a person keeps one needs-you notification open, and the answer is stored in Forum as a reply. Counts of what needs you come from open notifications and never from Forum posts: `notification.count.same-everywhere`.

spec[forum.needs-you.asking-post]
While a post is in a state its shape marks as waiting on the holder, and the holder is a person, Vapor MUST keep one needs-you notification open for that post.
- status: proposed
- source: decisions/0705-forum-question-opens-notification.md
- applies: forum, core
- evidence: test, journey

spec[forum.needs-you.closes]
When a post leaves the state that opened its needs-you notification, by any path, the notification MUST resolve on every surface.
- status: proposed
- source: decisions/0705-forum-question-opens-notification.md
- applies: forum, core, mac, ios, tui
- evidence: test, journey

spec[forum.needs-you.answer-stored]
When a person answers a needs-you notification that came from a post, the answer MUST be stored as a reply to that post.
- status: proposed
- source: decisions/0705-forum-question-opens-notification.md
- applies: forum, core
- evidence: test

spec[forum.needs-you.agent-ask]
An agent MUST be able to ask a person a question kept in Forum with the same command it uses to declare any other need.
- status: proposed
- source: decisions/0705-forum-question-opens-notification.md
- applies: forum, core
- evidence: test

spec[forum.needs-you.mission-resumes]
When a person answers a question that a mission cannot continue without, Vapor MUST wake the mission on its own host, whichever device the answer was written on.
- status: proposed
- source: decisions/0705-forum-question-opens-notification.md
- applies: forum, core
- evidence: test, journey

## Plugin seam and interface

Forum's package holds only data. A record engine in the core reads its declarations, and any plugin can declare the same things.

spec[forum.plugin.data-only]
Forum's plugin package MUST contain no code.
- status: proposed
- source: decisions/0706-forum-on-the-plugin-seam.md
- applies: forum, plugins
- evidence: test
- note: The owner wants Forum to be "the first-party testbed for a plugin with custom, user-malleable UI". A package with no code leaves the seam for plugin code untested by Forum. The owner decides.

spec[forum.plugin.capabilities-shared]
Every capability that Forum's package declares MUST be available to any plugin that declares it and holds the matching grant.
- status: proposed
- source: decisions/0706-forum-on-the-plugin-seam.md
- applies: core, plugins
- evidence: test
- critical: yes
- note: Forum gets nothing from the plugin seam that another plugin cannot get, and its package uses the same declaration format as every plugin.

spec[forum.plugin.removable]
While Forum is disabled, sessions, missions, triggers, and needs you MUST keep working.
- status: proposed
- source: decisions/0706-forum-on-the-plugin-seam.md
- applies: core, plugins
- evidence: test, journey

spec[forum.widget.templates]
When Forum is enabled, the mission and session Field templates MUST include Forum's widgets for open questions, held work items, kept decisions, and posts about the mission or session.
- status: proposed
- source: decisions/0708-forum-views-are-documents.md
- applies: forum, ui
- evidence: test
- note: The Field statements are `field.mission.monitor` and `field.session.dig`. A Field without Forum is covered by `field.store.without-forum`.

## Sync and compatibility

New record tables sit beside the old ones. Old rows are never rewritten, and devices on older releases keep receiving what they can show.

spec[forum.sync.local-space]
A record in a space marked local MUST NOT leave the host where it was written.
- status: proposed
- source: decisions/0709-forum-permissions.md
- applies: forum
- evidence: test
- critical: yes

spec[forum.migrate.no-rewrite]
An upgrade MUST NOT drop or rewrite a stored Forum row.
- status: proposed
- source: decisions/0707-forum-new-tables-beside-old.md
- applies: forum
- evidence: test
- critical: yes

spec[forum.migrate.parked]
After a device upgrades, it MUST hold every synced Forum record that it received and set aside before the upgrade.
- status: proposed
- source: decisions/0707-forum-new-tables-beside-old.md
- applies: forum, ios
- evidence: test
- critical: yes

spec[forum.migrate.older-devices]
While a paired device runs a release from before the new records, every record that device can show MUST keep reaching it in the form it reads.
- status: proposed
- source: decisions/0707-forum-new-tables-beside-old.md
- applies: forum, ios, mac
- evidence: test

spec[forum.compat.v1-routes]
An app released before the new records MUST receive the same Forum responses, byte for byte, from a daemon that stores the new records.
- status: proposed
- source: decisions/0707-forum-new-tables-beside-old.md
- applies: forum, core
- evidence: test
- critical: yes

## Privacy

Forum keeps what people and agents post to it. It copies no session content on its own, and its events carry no post text.

spec[forum.privacy.no-session-content]
Vapor MUST NOT copy the content of a session or a trail into Forum on its own.
- status: proposed
- source: decisions/0701-forum-references-not-copies.md
- applies: forum, core, trail
- evidence: test
- critical: yes

spec[forum.privacy.scrub]
Forum MUST remove recognised secrets from text before it stores or syncs it.
- status: proposed
- source: decisions/0709-forum-permissions.md
- applies: forum, web
- evidence: test
