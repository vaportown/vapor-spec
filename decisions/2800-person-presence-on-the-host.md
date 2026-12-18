# 2800. Person presence on the host

## Status

proposed

## Context

Vapor Browser learned to read whether the person is away, typing, on a call, or watching video before it brings a window forward. The owner then asked to "build this deeper into vapor, so like agents can quickly access this info easily", and approved a design on 2026-12-18. Presence is a fact about the person, not about one app, so every agent on the host should read the same answer.

The owner's approved behaviour for a window that needs the person: defer while away, open behind during a call or screen share, show without focus during video, and wait for a 1.5 second pause in typing for up to 8 seconds. An explicit request to show now overrides all of these. Those rules belong to the client that interrupts. This record covers the reading they consult.

## Decision

The daemon samples the host's signals and keeps one reading. Local clients read it, and they can wait for it to reach a set of states. The reading holds one state, the time that state began, the time of the sample, and the names of signals the host could not read. It never holds app names, window titles, process ids, or pages. The video signal looks at processes only to set aside keep-awake utilities and agents, and reduces them to yes or no.

The states, in order of precedence:

| State | Holds when |
| --- | --- |
| unknown | The host cannot read the person's session at all |
| away | The screen is locked, another login has the console, or no display is on |
| on a call | A microphone or camera is in use by another process |
| sharing | Screen Sharing or Remote Management serves the host |
| watching | A process holds the display on the way a video player does |
| typing | A key was pressed in the last 1.5 seconds |
| idle | No keyboard, mouse, or trackpad input for 5 minutes |
| available | None of the above |

The 1.5 second typing window is the owner's pause, so waiting for available also waits for a pause in typing. A signal the host cannot read counts as present. Interrupting a call costs more than waiting.

The daemon records a change event once the new state has held for 10 seconds, so a burst of typing does not fill the log. The read and the wait use the live state.

Presence stays on the host. The routes answer only local listeners, and the events stay in the host's own log, which the relay does not serve.

## Alternatives

Each app could keep its own probe, as Vapor Browser does. Every agent would then need an app to ask, and two apps could disagree. A reading with the readings behind it, such as idle seconds and the name of the video app, would help debugging, but agents would see what the person is doing in other apps.

## Consequences

A host without a probe reads unknown, which clients treat as a reason to ask the person in the usual way. A signal that needs an app's entitlement can come later from the Mac app. A queue that lets one agent interrupt at a time, routing of questions by presence, and Vapor Browser reading the daemon can all build on this reading.
