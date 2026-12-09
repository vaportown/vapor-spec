# Naming

The owner names each concept on purpose and may choose unconventional names. When the owner proposes a new name, the rename is done "thoroughly" and recorded in this spec, while released peers, stored data, and a client's own words keep working.

## One name per concept

The glossary is the single source of names. Code, interfaces, and documents follow it, and the name check in each repository counts what is left of a retired name.

spec[naming.glossary.single-source]
Every concept name used in code, interfaces, and documents MUST be the term the glossary gives it.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, browser, web, trail, forum, ui, trail-ui, plugins, spec
- evidence: test

spec[naming.harness.sense]
Every interface, command, and document MUST use harness alone only for what the glossary defines as a harness; a qualified use such as test harness keeps its usual meaning.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, browser, web, trail, forum, guides
- evidence: test

spec[naming.session.sense]
Every interface, command, and document MUST call what the glossary defines as a session a session.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, web, forum, plugins, guides
- evidence: test, journey

spec[naming.trail.sense]
The word trail alone MUST mean the record of a session.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, web, trail, guides
- evidence: test

spec[naming.provider.sense]
The word provider MUST mean one of the supported products whose harnesses Vapor runs: Claude, Codex, or Antigravity.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, web, trail
- evidence: test

spec[naming.vendor.sense]
The company whose models a provider serves MUST be called the vendor.
- status: proposed
- source: decisions/0806-provider-and-vendor-words.md
- applies: core, mac, ios, web, trail
- evidence: test

spec[naming.session.qualified]
Every other kind of session MUST carry a qualifier wherever it is named: native session, Rex session, or sign-in session.
- status: proposed
- source: decisions/0805-one-session-one-id.md
- applies: core, tui, mac, ios, browser, web, trail
- evidence: test

## Thorough renames

A rename lands in layers behind a count that may only fall. Recorded exceptions cover senses the glossary keeps for the old word, frozen formats, a client's own words, and historical records.

spec[naming.rename.thorough]
When the owner renames a concept, every repository MUST replace the retired name thoroughly, and the glossary MUST record the rename.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios, browser, web, trail, forum, ui, trail-ui, plugins, spec
- evidence: test
- note: Owner: "we should do the rename thoroughly and note this in a canonical single source of truth spec." The places where a retired name stays are proposed in `naming.rename.exception-reason`, `naming.rename.confined`, `naming.native.kept`, `naming.id.kept`, and the compatibility statements below, and wait on the owner.

spec[naming.rename.owner-rules]
A term MUST be marked ruled only when its source is a dated owner input.
- status: proposed
- source: decisions/0801-public-spec-private-input.md
- applies: spec
- evidence: test

spec[naming.rename.count-falls]
In every repository, the count of a retired name MUST NOT rise.
- status: proposed
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- applies: core, tui, mac, ios, browser, web, trail, forum, ui, trail-ui, plugins, guides, spec
- evidence: test
- critical: yes

spec[naming.rename.exception-reason]
Each place where a retired name stays MUST be a recorded exception with a reason.
- status: proposed
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- applies: core, tui, mac, ios, browser, web, trail, forum, ui, trail-ui, plugins, guides
- evidence: test

spec[naming.rename.exception-home]
Exceptions to the name check MUST be recorded in vapor-spec and never in a product repository's own files.
- status: proposed
- source: decisions/0802-pin-a-release-and-check-every-change.md
- applies: spec
- evidence: test
- note: Today's format keeps exceptions in each product repository's spec configuration. `FORMAT.md` lists this as a planned change, made when the owner accepts this statement.

spec[naming.rename.confined]
A retired name that a frozen format requires MUST appear only inside the repository's compatibility modules and the frozen fixtures its exceptions list.
- status: proposed
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- applies: core, tui, mac, ios, web, trail, plugins
- evidence: test

spec[naming.native.kept]
A rename MUST NOT change a word that belongs to a client's own interface, file format, or screen text.
- status: proposed
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- applies: core, trail, browser
- evidence: test

spec[naming.id.kept]
A rename MUST NOT change the value of any stored identifier.
- status: proposed
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- applies: core, mac, ios, web, trail, browser
- evidence: test

## One id per session

The id a session's wrapper holds at spawn is the session's one id on every new wire format. Trail ids are derived from it as the trail statements describe.

spec[naming.session.one-id]
On every wire format that uses glossary names, a session MUST have exactly one id.
- status: proposed
- source: decisions/0805-one-session-one-id.md
- applies: core, mac, ios, web, plugins
- evidence: test

spec[naming.session.no-round-trip]
A session that a person starts by hand MUST get its id without a call to the daemon.
- status: proposed
- source: decisions/0805-one-session-one-id.md
- applies: core
- evidence: test

spec[naming.session.env-id]
Inside a session that Vapor starts, the session id in the environment MUST equal the id that Vapor's interfaces show for that session.
- status: proposed
- source: decisions/0805-one-session-one-id.md
- applies: core, plugins
- evidence: test

## Wire formats and routes

Released formats keep their bytes. New names and new routes arrive beside them, and an app or command-line tool learns what a daemon serves from its list of features.

spec[naming.compat.v1-frozen]
Every wire format released before a rename MUST keep its bytes for as long as any released host, app, or plugin reads it.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, mac, ios, web, plugins
- evidence: test
- critical: yes

spec[naming.compat.new-routes+2]
A new route MUST be added to the new route version and never to the frozen one, except the daemon's feature list.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, web
- evidence: test

spec[naming.compat.features]
An app or command-line tool MUST learn which new routes a daemon serves only from the daemon's list of features, never from a version number.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, tui, mac, ios, web
- evidence: test

spec[naming.compat.features-route]
The daemon MUST publish its feature list, its version, and its protocol range at one route in the first route version.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

spec[naming.compat.no-feature-list]
When a daemon publishes no feature list, an app or command-line tool MUST treat it as serving no new routes, and MAY read its version only to tell the person to update or restart it.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, tui, mac, ios
- evidence: test

spec[naming.compat.one-map]
Each retired wire name MUST map to exactly one new name in one shared map.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, web, mac
- evidence: test

spec[naming.compat.one-harness-form]
Every wire format that uses glossary names MUST carry a harness in one form: the frozen record under glossary names plus the fields that routing adds.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, mac, ios, web
- evidence: test

spec[naming.compat.older-daemon]
When a newer command-line tool or app meets an older daemon, every command the older daemon supports MUST still work.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, tui, mac, ios, web
- evidence: test

spec[naming.compat.relay-twin]
Every route under a new name MUST be reachable through the relay wherever its frozen twin is.
- status: proposed
- source: decisions/0803-new-wire-names-beside-frozen-shapes.md
- applies: core, web
- evidence: test

## What leaves the host

One table, the redaction table, lists every key that can carry a local path or session content under every name the key has, so a renamed key cannot leak.

spec[naming.compat.redaction-removed]
A wire key that the redaction table marks as removed MUST be absent from everything sent off the host, under every name it has.
- status: proposed
- source: decisions/0804-one-table-for-path-keys.md
- applies: core, web
- evidence: test
- critical: yes

spec[naming.compat.redaction-listed]
A local path MUST NOT leave the host under a key that the redaction table does not list.
- status: proposed
- source: decisions/0804-one-table-for-path-keys.md
- applies: core, web
- evidence: test
- critical: yes

spec[naming.compat.relay-content]
On a wire format that uses glossary names, a session's prompt and working folder MUST NOT leave the host through the relay unless trail content relay is on.
- status: proposed
- source: decisions/0804-one-table-for-path-keys.md
- applies: core, web
- evidence: test
- critical: yes

## Old names keep working

Retired commands, flags, keys, variables, and plugin names keep their behaviour with no end date. Help and output show only glossary names.

spec[naming.compat.alias]
Every retired command, flag, configuration key, and environment variable MUST keep working with the same behaviour as its replacement.
- status: proposed
- source: decisions/0807-old-names-keep-working.md
- applies: core, trail, browser
- evidence: test

spec[naming.compat.help]
Help text and command output MUST show only glossary names.
- status: proposed
- source: decisions/0807-old-names-keep-working.md
- applies: core, tui, trail, browser
- evidence: test

spec[naming.compat.older-config]
A configuration file that an older daemon reads MUST NOT gain a key that the older daemon rejects.
- status: proposed
- source: decisions/0807-old-names-keep-working.md
- applies: core
- evidence: test

spec[naming.compat.plugin-names]
A plugin whose manifest names retired events, capabilities, or decision points MUST keep receiving the same events and requests with the same payloads.
- status: proposed
- source: decisions/0807-old-names-keep-working.md
- applies: core, plugins
- evidence: test

spec[naming.compat.plugin-unknown]
When a plugin manifest names an event that is neither registered nor a retired alias, Vapor MUST report it when the plugin loads.
- status: proposed
- source: decisions/0807-old-names-keep-working.md
- applies: core, plugins
- evidence: test

spec[naming.compat.both-keys]
While a key between Vapor and Vapor Trail is being renamed, the reader MUST accept the retired key and the new key.
- status: proposed
- source: decisions/0806-provider-and-vendor-words.md
- applies: core, trail
- evidence: test

spec[naming.compat.keys-agree]
While a key between Vapor and Vapor Trail is being renamed, the reader MUST refuse a message in which the retired key and the new key disagree.
- status: proposed
- source: decisions/0806-provider-and-vendor-words.md
- applies: core, trail
- evidence: test

## Stored data

A stored format that another release or another host reads is frozen and replaced, never renamed in place. A host-local rename runs behind a copy and a release that refuses newer data.

spec[naming.compat.stored-loads]
Data stored by any released version MUST load after a rename without loss.
- status: proposed
- source: decisions/0808-storage-follows-the-wire.md
- applies: core, mac, ios, web, trail
- evidence: test
- critical: yes

spec[naming.compat.migration-copy]
Before a storage migration changes data, Vapor MUST copy the store beside itself.
- status: proposed
- source: decisions/0808-storage-follows-the-wire.md
- applies: core, trail
- evidence: test

spec[naming.compat.earlier-release]
After a storage rename, every release that checks the store's version MUST either read the data or refuse to start with a message that names the fix.
- status: proposed
- source: decisions/0808-storage-follows-the-wire.md
- applies: core, trail
- evidence: test
