# Presence

Presence tells agents whether the person at a host is free to be interrupted. The owner asked that it "build this deeper into vapor, so like agents can quickly access this info easily", and approved on 2026-12-18 a design where the daemon keeps one reading per host and every agent reads it there.

## The reading

spec[person.presence.one-reading]
Each host's daemon MUST keep one presence reading for the person at that host and serve it to local clients as a state and the time that state began.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.coarse]
A presence reading MUST NOT name an app, a window title, a process, or a page, and MUST carry only its state, its times, and which signals the host could not read.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.presence.stays-on-host]
The daemon MUST NOT send a presence reading or its change events to another host or through the relay.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.presence.unknown]
When a host cannot read the person's session, such as on a platform without a probe or outside a graphical login, the state MUST be unknown.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.precedence]
The state MUST be the first that holds of away, on a call, sharing the screen, watching, typing, idle, and available.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.unread-is-busy]
When the host cannot read a signal that would make the person busy, the state MUST treat that signal as present, so an unread microphone reads as on a call and never as available.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test
- critical: yes

## Changes and waiting

spec[person.presence.change-event]
When a presence state has held for a settling period and differs from the last one recorded, the daemon MUST record one event with the new state and the time it began.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.wait]
A client MAY wait for the presence state to reach one of a set of states, and the wait MUST end at its time limit with the state at that moment.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
