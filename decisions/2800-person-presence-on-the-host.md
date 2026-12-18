# 2800. Person presence on the host

## Status

proposed

## Context

Vapor Browser learned to read whether the person is away, typing, on a call, or watching video before it brings a window forward. The owner then asked to "build this deeper into vapor, so like agents can quickly access this info easily". The owner approved a design on 2026-12-18. Presence is a fact about the person, not about one program, so every agent on the host should read the same answer.

The owner also approved defaults for a window that needs the person:

- While the person is away, wait until they return.
- During a call or a screen share, open behind the active window.
- During video, show without taking focus.
- While the person types, wait for a 1.5 second pause, for up to 8 seconds.
- An explicit request to show at once overrides all of these.

Those rules belong to the program that interrupts. This record covers the reading they consult.

## Decision

The daemon samples the host's probes and keeps one reading. Local programs read it, and they can wait for it to reach a set of states. The reading holds one state, the time that state began, the time of the sample, and the probes the host could not read. It never holds application names, window titles, process ids, or pages. The video probe looks at processes only to set aside keep-awake utilities and agents, and reduces them to yes or no.

The states, in order of precedence:

| State | Holds when |
| --- | --- |
| unknown | The host cannot read the person's session at all |
| away | The screen is locked, another login has the console, or no display is on |
| on a call | A program other than Vapor uses a microphone or camera |
| sharing | Screen Sharing or Remote Management serves the host |
| watching | A program keeps the display awake the way a video player does |
| typing | A key was pressed within the typing window, 1.5 seconds |
| idle | No keyboard, mouse, or trackpad input for the idle period, 5 minutes |
| available | None of the above |

The typing window matches the owner's default pause for Vapor Browser, so waiting for available also waits for that pause. A program that wants a longer pause can wait for available and then wait again. While the session is readable, a busy probe the host cannot read counts as present. Interrupting a call costs more than waiting.

The daemon records a change event once the new state has held for the settling period, 10 seconds, so a burst of typing does not fill the log. The read and the wait use the live state.

Presence stays on the host. The daemon answers presence reads only on its Unix socket and loopback listener. Its events stay in the host's own log, which the relay does not serve. A trigger that a person writes can still forward an event elsewhere, and that is the person's choice.

## Alternatives

Each program could keep its own probe, as Vapor Browser does. Every agent would then need a program to ask, and two programs could disagree. A reading with its raw values, such as idle seconds and the name of the video player, would help debugging. Agents would then see what the person is doing in other programs.

## Consequences

A host without a probe reads unknown, and programs ask the person in the usual way. A probe that needs an application entitlement can come later from the Mac app. Three later steps can build on this reading:

- A queue that lets one agent interrupt at a time.
- Routing of questions by presence.
- Vapor Browser reading the daemon, with its own probe as a fallback.
