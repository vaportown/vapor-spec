# Sync of session records

What a session record carries when it leaves its device through sync, what a host keeps of its own records, and what released apps still read. These rules cover sync only. A title a person pinned is sent as written, session facets leave by an allow-list (below), and the link that lets a person's own devices reach each other through the relay still carries session records in transit.

## What leaves the device

A session record leaves its device with the person's words and paths left out, not encrypted. The device's own copy and its search index keep the real values.

spec[sync.never.prompt]
When a session record leaves its device through sync, its prompt, folder, project, headline, attention message, and the names of its terminal session, window, and block MUST be sent empty, whether the record is this host's or another's and whenever its change was queued.
- status: proposed
- source: decisions/1609-session-records-leave-their-host-blank.md
- applies: core
- evidence: test
- critical: yes
- note: This holds for sync only. A title a person pinned is sent as written, session facets leave by the allow-list in `sync.facets.readable-blank` and `sync.facets.allow-list`, and the link between a person's own devices through the relay still carries session records in transit.

spec[sync.compat.released-apps]
A session record sent through sync MUST keep every field a released app reads, and the title of a session no person pinned MUST be sent as one constant neutral title.
- status: proposed
- source: decisions/1609-session-records-leave-their-host-blank.md
- applies: core
- evidence: test
- critical: yes
- note: The neutral title reads "Session on another computer".

## What a host keeps

spec[sync.own-record.kept]
A host MUST keep the prompt, folder, project, headline, attention, terminal names, and title of its own session records against any copy that arrives through sync, whatever its stamp, and MUST take from that copy only a title a person pinned that is not the neutral title, and an unpin. A record the host ran and deleted MUST keep these values when another device writes it again.
- status: proposed
- source: decisions/1609-session-records-leave-their-host-blank.md
- applies: core
- evidence: test
- critical: yes
- note: The rest of the merge applies to a host's own record as before, so a state written elsewhere still reaches it.

## Session facets

Until session records are sealed end to end, the facets of a session leave a device by an allow-list, whether they travel inside the session record or as session facet rows. A synced session record still carries, readable: a title a person pinned, and whether the title is pinned; the provider, model, and tier; the provider login's id; the state, the kind of attention, and when it began; the record's times; the host, session, and task ids and its origin; the native conversation id and the login id recorded with it and with a resume; when a session was found lost; the trigger, firing, and action ids, the cause event number, and the depth of a trigger's session; mission ids, run ids, and the work class; the routing class; the settings hash and which layer set each key; the session art's icon digest, fallback glyph, accent colour, and icon image; the landing's number, phase, check counts, and merge flags; the name of every facet namespace, including one a plugin wrote, whose content leaves blank while its name does not; and each field's sync stamp, which names the device that wrote it. No prompt text is among them.

spec[sync.facets.readable-blank]
Until session records are sealed end to end, a session's landing facet MUST leave its device through sync with its repository, link, and detail blank, and every facet a plugin wrote MUST leave blank, while ids, counters, and session art MAY leave as they are.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes
- note: A synced session record still carries, readable: a title a person pinned, and whether the title is pinned; the provider, model, and tier; the provider login's id; the state, the kind of attention, and when it began; the record's times; the host, session, and task ids and its origin; the native conversation id and the login id recorded with it and with a resume; when a session was found lost; the trigger, firing, and action ids, the cause event number, and the depth of a trigger's session; mission ids, run ids, and the work class; the routing class; the settings hash and which layer set each key; the session art's icon digest, fallback glyph, accent colour, and icon image; the landing's number, phase, check counts, and merge flags; the name of every facet namespace, including one a plugin wrote, whose content leaves blank while its name does not; and each field's sync stamp, which names the device that wrote it. No prompt text is among them.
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
