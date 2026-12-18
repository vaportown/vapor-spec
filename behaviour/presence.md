# Presence

Presence tells agents whether the person at a host is free to be interrupted. The owner asked to "build this deeper into vapor, so like agents can quickly access this info easily". On 2026-12-18 the owner approved a design where the daemon keeps one reading per host and every agent reads it there.

## The reading

spec[person.presence.one-reading]
Each host's daemon MUST keep one presence reading for the person at that host. It MUST serve that reading to local programs as a state and the time the state began.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.coarse]
A presence reading MUST NOT name an application, a window title, a process, or a page.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.presence.fields]
A presence reading MUST carry only its state, the time the state began, the time of the sample, and the probes the host could not read.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.stays-on-host]
The daemon MUST NOT serve a presence reading or its change events through the relay or through a listener on another interface.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

## States

spec[person.presence.unknown]
When a host cannot read the person's session, such as on a platform without a probe or outside a graphical login, the state MUST be unknown.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.precedence]
The state MUST be the first that holds of unknown, away, on a call, sharing, watching, typing, idle, and available.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.away]
The state MUST be away while the screen is locked, another login has the console, or no display is on.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.on-call]
The state MUST be on a call while any program other than Vapor uses a microphone or a camera.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.sharing]
The state MUST be sharing while the operating system's screen sharing serves the host.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.watching]
The state MUST be watching while a program keeps the display awake the way a video player does, and a keep-awake utility or an agent MUST NOT count.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.typing]
The state MUST be typing while the last key press falls within the typing window.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.idle]
The state MUST be idle while the last keyboard, mouse, or trackpad input is older than the idle period.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.unread-is-busy]
While the session is readable, a probe that would make the person busy MUST count as present when the host cannot read it. An unread microphone reads as on a call.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test
- critical: yes

## Changes and waiting

spec[person.presence.change-event]
When the presence state changes and the new state holds, the daemon MUST record one event with the new state and the time it began.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.presence.settle]
The daemon MUST record a change only after the new state has held for the settling period, so a brief state records nothing.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test

spec[person.presence.wait]
A local program MAY wait for the state to reach one of a set of states. The wait MUST end at its time limit with the state at that moment.
- status: proposed
- source: decisions/2800-person-presence-on-the-host.md
- applies: core
- evidence: test
