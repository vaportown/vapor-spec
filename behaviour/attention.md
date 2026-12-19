# Attention

Every session on a host shares one person. When two agents want that person at once, they take turns. On 2026-12-18 the owner approved the rules marked accepted: an agent asks the daemon for the person's attention with a purpose and an urgency, waits in line, and interrupts only while it holds the attention. The presence reading decides how the holder may show itself. Decision 2801 records the choices an agent made.

## One holder at a time

spec[person.attention.one-holder]
Each host's daemon MUST let at most one program hold the person's attention at a time.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.attention.request]
A local program MUST be able to ask for the person's attention with a purpose and an urgency, and MAY mark the request to show at once.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.purposes]
The purpose of an attention request MUST be one of window, question, or approval.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.attention.order]
Requests MUST wait in one line per host, urgent requests ahead of the rest, and otherwise in the order they arrived.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.attention.ends]
A hold MUST end when its holder releases it, when its time runs out, or when the process or session that holds it exits.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.attention.next]
When a hold ends, the daemon MUST apply the presence rules to the next request in line without waiting for another request to arrive.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.abandoned]
A waiting request MUST end when the program that made it has not asked about it for fifteen seconds past the end of its last wait.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.attention.renew]
The holder MAY extend its hold by asking again before the hold ends.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

## How presence decides

spec[person.attention.away]
While the person is away, the daemon MUST NOT grant a request that is neither urgent nor marked to show at once.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.call]
While the person is on a call or sharing, the daemon MUST grant the request with a presentation that opens behind the active window and takes no focus.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.attention.watching]
While the person is watching, the daemon MUST grant the request with a presentation that shows without taking focus.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.typing]
While the person is typing, the daemon MUST wait for a 1.5 second pause before it grants the request at the head of the line, and after 8 seconds at the head of the line MUST grant it with a presentation that shows without taking focus.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.override]
A request that is urgent or marked to show at once MUST ignore the presence state and be granted with a presentation that takes focus.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test

spec[person.attention.override-waits]
A request that is urgent or marked to show at once MUST still wait for the current holder to finish.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.attention.unknown]
When the presence state is unknown, idle, or available, the daemon MUST grant the request with a presentation that takes focus.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.attention.stays-on-host]
The daemon MUST serve attention requests only on its Unix socket and loopback listener.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test
- critical: yes

## Questions by presence

spec[person.ask.away-to-phone]
When a question's notification is delivered to wherever the person is and the person is away, the daemon MUST deliver it to the phone instead of this host's screen.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- note: A phone delivery carries no text an agent wrote unless the person turned that on (`notification.push.no-agent-text`).

spec[person.ask.quiet]
When a question's notification is delivered to wherever the person is and the person is on a call or sharing, the daemon MUST mark the delivery to show without a window or a sound.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test
- critical: yes

spec[person.ask.takes-attention]
When the person is neither away, on a call, nor sharing, `vapor ask` MUST hold the person's attention before it opens the question.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- note: person.ask.open-without-attention proposes an exception to this rule.

spec[person.ask.quiet-when-held]
When a question's notification is delivered to wherever the person is and another program holds the person's attention, the daemon MUST mark the delivery to show without a window or a sound.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test
- critical: yes

spec[person.ask.open-without-attention]
As an exception to `person.ask.takes-attention`, when `vapor ask` does not hold the person's attention after 60 seconds, after the whole `--wait` when that is shorter, or at once with `--no-wait`, it MAY open the question without the attention.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.ask.hold-limit]
`vapor ask` MUST stop extending its hold on the person's attention ten minutes after the hold was granted.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.ask.release]
`vapor ask` MUST release the person's attention when the wait for the answer ends, or at once when it does not wait.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test

spec[person.ask.away-bit]
Of the presence reading, only whether the person is away MAY leave the host.
- status: accepted
- source: owner 2026-12-18
- applies: core
- evidence: test
- critical: yes

spec[person.ask.away-bit-by-surface]
Whether the person is away MUST leave the host only as the surface a delivery chose, never as a presence state.
- status: proposed
- source: decisions/2801-one-program-holds-the-persons-attention.md
- applies: core
- evidence: test
- critical: yes
