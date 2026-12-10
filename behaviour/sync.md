# Sync of session records

What a session record carries when it leaves its device through sync, what a host keeps of its own records, and what released apps still read. These rules cover sync only. A title a person pinned is sent as written, session facets are sent as they are, including the one that names the repository, and the link that lets a person's own devices reach each other through the relay still carries session records in transit.

## What leaves the device

A session record leaves its device with the person's words and paths left out, not encrypted. The device's own copy and its search index keep the real values.

spec[sync.never.prompt]
When a session record leaves its device through sync, its prompt, folder, project, headline, attention message, and the names of its terminal session, window, and block MUST be sent empty, whether the record is this host's or another's and whenever its change was queued.
- status: proposed
- source: decisions/1609-session-records-leave-their-host-blank.md
- applies: core
- evidence: test
- critical: yes
- note: This holds for sync only. A title a person pinned is sent as written, session facets are sent as they are, including the one that names the repository, and the link between a person's own devices through the relay still carries session records in transit.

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
