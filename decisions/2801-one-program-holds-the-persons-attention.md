# 2801. One program holds the person's attention

## Status

proposed

## Context

Decision 2800 gave each host one presence reading. Every session on the host shares the person it describes, so two agents that each read "available" can still interrupt at the same moment. On 2026-12-18 the owner approved three follow-up steps: a line in the daemon that lets one agent interrupt at a time, routing of `vapor ask` by presence, and Vapor Browser reading the daemon. The owner also approved the presence defaults Vapor Browser already applies before it shows a window:

- While the person is away, wait until they return.
- During a call or a screen share, open behind the active window and take no focus.
- During video, show without taking focus.
- While the person types, wait for a 1.5 second pause, for up to 8 seconds.
- An explicit request to show at once, or an urgent one, overrides these.

## Decision

The daemon keeps one line of attention requests per host. A program asks with a purpose (window, question, or approval), an urgency, and how long it wants to hold the attention. The daemon answers with the request's state (waiting, held, or ended), the presence state, how many requests are ahead, and, once held, a presentation: `front`, `no_focus`, or `behind`. The program shows itself the way the presentation says and releases the attention when it is done.

Only the request at the head of the line can be granted, and only while no one holds the attention. Urgent requests go ahead of the others; otherwise the line keeps arrival order. The presence state then decides:

| Presence | Head of the line |
| --- | --- |
| away | waits |
| on a call, sharing | granted, `behind` |
| watching | granted, `no_focus` |
| typing | waits for the pause; after 8 seconds at the head, granted `no_focus` |
| idle, available, unknown | granted, `front` |
| any, urgent or marked to show at once | granted, `front` |

An unknown state grants `front` because the host has nothing to defer to, which matches Vapor Browser on a host without a reading. The typing limit counts from the moment the request reaches the head while the person types, so a request that waited behind another holder still gets the full pause.

A hold ends when its holder releases it, when its time runs out (two minutes unless the program asks for up to ten), or when its holder exits. The holder is the process whose id the program gave, or the session whose token made the request. A waiting request ends when its program has not asked about it for fifteen seconds past its last wait, so a program that crashed never blocks the line. Asking again with the request's id extends a hold, which lets `vapor ask` keep the attention while it waits for an answer, for up to ten minutes.

Questions follow the person. The built-in trigger delivers a question to `present`, which means wherever the person is. When the person is away, the daemon writes that delivery for the phone. On a call or a screen share it writes the delivery for this host and marks it quiet, so no window or sound appears on a shared screen. Otherwise `vapor ask` holds the attention before it opens the question and releases it when the wait for the answer ends. A question asked with `--no-wait` releases the attention as soon as the question is open, so one agent cannot block the line for minutes. The owner's rule allowed holding a question during a call; quiet delivery keeps the question in the inbox for later, which serves the same end. A delivery to the phone carries no text an agent wrote unless the person turned that on, as for every phone delivery.

A question waits at most 60 seconds for the attention, or the whole `--wait` when that is shorter, and does not wait with `--no-wait`. Waiting longer would keep the question out of the inbox. When the wait ends without the attention, `vapor ask` opens the question anyway. While another program holds the attention, the daemon delivers the question, and each later reminder, quietly as on a call. `vapor ask` stops extending its hold ten minutes after it was granted, so one unanswered question cannot block other agents for hours. A question opened at once with `--no-wait` while the person types, with no one holding the attention, is delivered normally. On 2026-12-19 the owner accepted the exception that opens a question without the attention after the wait; the accepted rule that `vapor ask` holds the attention first still applies until then.

Presence stays on the host. The attention routes, like the presence route, answer only on the Unix socket and the loopback listener. The one fact that can leave the host is that a delivery went to the phone, which implies the person was away. The daemon sends no presence state, time, or unread probe through the relay to route it.

## Alternatives

Each program could keep reading presence and decide alone, as Vapor Browser does today. Two agents would then interrupt together whenever the person became available. A lock with no presence policy would serialize interruptions but would still pop a window during a call; the owner wanted both.

The line could grant every waiting request in parallel when they share a purpose, such as two questions. The person would still see two prompts at once, which the owner's "only one agent interrupts you at a time" rules out.

Routing to the phone could send the presence state to the relay so that the relay decides. That would move presence off the host, which decision 2800 forbids; choosing the surface on the host keeps the relay to one coarse bit.

## Consequences

An agent that wants to interrupt takes the attention first and may wait behind another. Vapor Browser can show its windows through the same line, and falls back to its own probe and policy when no daemon answers. The glossary's ruled term `needs you` lists `attention` among the words to refuse, in the sense of a session that cannot continue. This record uses the word for the turn to interrupt, a different concept. On 2026-12-19 the owner kept both words: "needs you" for what waits on the person, "attention" for the turn to show it. A hold that shows with focus keeps its presentation when presence changes during the hold; the holder can read presence again. A phone surface does not yet read deliveries written for the phone; until one does, a question for an away person waits in the inbox, where every surface lists it.
