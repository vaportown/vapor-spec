# Sync of session records

What a session record carries when it leaves its device through sync, what a host keeps of its own records, and what released apps still read. These rules cover sync only. Every record carries a neutral title. Session facets leave by an allow-list, and the link that lets a person's own devices reach each other through the relay still carries session records in transit.

## What leaves the device

A session record leaves its device with the person's words and paths left out, not encrypted. The device's own copy and its search index keep the real values.

spec[sync.never.prompt]
When a session record leaves its device through sync, its prompt, folder, project, headline, attention message, and the names of its terminal session, window, and block MUST be sent empty, whether the record is this host's or another's and whenever its change was queued.
- status: proposed
- source: decisions/1609-session-records-leave-their-host-blank.md
- applies: core
- evidence: test
- critical: yes
- note: This holds for sync only. Each session carries a neutral title. Session facets leave by the allow-list in `sync.facets.readable-blank` and `sync.facets.allow-list`, and the link between a person's own devices through the relay still carries session records in transit.

spec[sync.compat.released-apps+2]
A synced session record MUST preserve the fields read by released apps, send one neutral title, and mark it unpinned, including on a retry of a queued change.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: core
- evidence: test
- critical: yes
- note: The neutral title reads "Session on another computer".

## What a host keeps

spec[sync.own-record.kept+2]
A host MUST preserve its own prompt, folder, project, activity line, attention, terminal names, and generated title against any synced copy, including an older title edit. The same rule MUST apply if another device writes the session again after local deletion.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: core
- evidence: test
- critical: yes
- note: The activity line includes the local headline. A change of state can reach the host without transferring a title.

## Session facets

The allow-list applies whether session facets travel in a session record or in separate rows. Until session records have end-to-end sealing, the following values are readable in sync.

- A neutral title, an inactive pin flag, provider, model, tier, and the provider login id.
- State, the kind of attention, when it began, the record's times, host and session identifiers, the origin, native session and login identifiers, resume information, and the time a session was found lost.
- Trigger, firing, action, cause event, depth, mission and run identifiers, work and routing classes, the settings hash, and the layer for each key.
- Session art, icon digest, fallback glyph, accent colour, and icon image.
- Landing number, phase, check counts, and merge flags.
- Facet namespace names, including plugins whose content is blank, and each field's sync stamp identifying the writing device.

The prompt stays on the host.

spec[sync.facets.readable-blank]
Until session records are sealed end to end, a session's landing facet MUST leave its device through sync with its repository, link, and detail blank, and every facet a plugin wrote MUST leave blank, while ids, counters, and session art MAY leave as they are.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes
- note: The list under Session facets covers the readable values, including the neutral title. Neither a generated title nor a legacy edit leaves through sync.
- note: This holds for sync only: the link between a person's own devices through the relay still carries whole session records in transit.

spec[sync.facets.allow-list]
A session facet MUST leave its device as it is only when its namespace is on a built-in allow-list of namespaces whose values are ids, counters, states, times, a class, a version, a colour, a glyph, or a digest; every other namespace MUST leave as an empty value with its key kept, in the session record and in each session facet row.
- status: proposed
- note: A namespace on the list leaves whole: Vapor checks no field inside it, so the code that writes it must keep to those kinds of value.
- source: decisions/1612-session-facets-leave-by-an-allow-list.md
- applies: core
- evidence: test
- critical: yes

spec[sync.facets.typed-fields]
The landing facet MUST leave its device with only its number, phase, check counts, and merge flags, and session art with only its icon digest, a short fallback glyph, and its accent colour, each only when it has its known type; a field that is unknown or has the wrong type MUST be dropped.
- status: proposed
- source: decisions/1612-session-facets-leave-by-an-allow-list.md
- applies: core
- evidence: test
- critical: yes

spec[sync.facets.relay-same]
The relay MUST apply the same facet allow-list to every session record and session facet row it receives, and the client and the relay MUST each be tested against one shared set of cases.
- status: proposed
- source: decisions/1612-session-facets-leave-by-an-allow-list.md
- applies: core, web
- evidence: test
- critical: yes

spec[sync.facets.origin-keeps]
On the host that ran a session, a facet that arrives equal to the blanked form of that host's own differing value MUST NOT replace that value, and a landing facet for the same pull request that arrives with a blank repository, link, or detail MUST NOT replace that host's own values for them, whatever its stamp.
- status: proposed
- source: decisions/1612-session-facets-leave-by-an-allow-list.md
- applies: core
- evidence: test

spec[sync.facets.queued-rewritten]
Session records and session facet rows that an older build queued readable MUST be rewritten by the facet allow-list once, when the store opens, before any of them is sent.
- status: proposed
- source: decisions/1612-session-facets-leave-by-an-allow-list.md
- applies: core
- evidence: test

## End-to-end sealed companion fields

Decision 1404 adds end-to-end device-group sealing for personal sync without altering the outer fields read by released v1 apps.

spec[sync.sealed.companion-cutover]
End-to-end sealed session fields and facets MUST travel in a companion `_sealed` column or a versioned synced table while leaving outer v1 session fields in their blanked, neutral-title form for released apps, and plaintext v1 Forum dual-writes MUST stop only after every active device in the device group advertises `sealed-sync-v1`.
- status: proposed
- source: decisions/1404-end-to-end-sealed-personal-sync.md
- applies: core, mac, ios, web
- evidence: test
- critical: yes
