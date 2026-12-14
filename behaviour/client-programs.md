# Client programs

A client program is a person's own program that drives Vapor on the same computer through a typed client library or an MCP surface. It acts under one grant the person gave it, never under the person's authority. It may run one-shot work, act on kept missions the person named, read what it started, and wait. It never steers or interrupts a session, and Vapor never waits on it. Vapor does not offer this yet; the statements below are the design.

## Authority

spec[client-program.typed-library]
Vapor MUST offer a typed client library through which a person's own program drives missions.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- note: Its name, where it lives, and its licence wait on the owner.

spec[client-program.no-ambient-authority]
Vapor MUST attribute every request that carries a client program's token to that client program and MUST check it against that client program's grant, never the person's.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.allow-list+2]
Every `/v2` vocabulary request MUST pass both the command catalogue's caller-kind check for the authenticated principal and the principal's grant check. Vapor MUST refuse any command outside the closed allow-list for client programs when the grant is given and when the command is admitted.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.person-only-refused]
Vapor MUST refuse every act the command catalogue marks person-only when a client program sends it.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.permissions-within-grant]
Vapor MUST refuse a session start from a client program whose permission mode is wider than the client program's grant or wider than reviewed.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.no-steer]
A client program MUST NOT steer or interrupt a running session; its prompts MUST wait for the end of the session's turn.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.grant-by-person]
A client program's grant MUST come only from a command the person types on that computer.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.secret-hashed]
Vapor MUST show a client program's secret once and MUST store only a hash of it, and requests MUST carry a short-lived token instead of the secret.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes

spec[client-program.token-exchange]
A client program MUST get each short-lived token by exchanging its secret with the daemon on the same computer.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.prompt-within-reviewed]
A client program MUST prompt or continue only a session whose recorded permission mode is no wider than reviewed, with an unknown mode counted as the widest.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.start-ask]
A session a client program starts MUST default to the ask mode.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.fuel-per-client]
Fuel MUST be counted per client program, across all its missions.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.revocable]
The person MUST be able to see and revoke each client program, and after revocation Vapor MUST NOT start any command that client program sent.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core, mac, tui
- evidence: test, journey

## Delivery and failure

spec[client-program.admission-idempotent]
Sending the same command with the same request id from the same issuer MUST be admitted at most once and MUST return the first answer, and a reuse with different arguments MUST be refused.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.unknown-not-retried]
The client library MUST NOT send again, by itself, a command whose outcome is unknown.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.cursor-no-silent-skip+2]
Event reads on `/v2/events` MUST require authentication, filter rows to the caller's grant scope, and advance the returned cursor past scanned watermark rows even when zero rows match that filter. A resuming subscription MUST continue from its cursor after either side restarts and report a gap or a new event sequence instead of skipping it.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.never-blocks-daemon]
A step, a session, or a wrapper report MUST NOT wait on a client program.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.death-no-effect]
A client program that stops MUST leave its missions and sessions running under the daemon's supervision.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.one-shot-result]
One-shot work a client program starts MUST be an ephemeral mission with one session, and its result MUST stay readable to that client program after the mission ends.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

## Shape and home

spec[client-program.local-only]
The client library MUST connect only to a daemon on the same computer and MUST NOT open a listener.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.generated-from-catalogue]
The client library's command and event types MUST be generated from fixtures that the kernel's own tests check against its catalogue, and a test MUST fail when they differ.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.not-in-daemon]
The client library MUST NOT be linked into any program Vapor ships.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test

spec[client-program.mcp-same-grant]
The MCP surface MUST be generated from the command catalogue, MUST act under the same grant as the client program it is registered as, and MUST NOT offer a tool outside that grant.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes

spec[client-program.mcp-session+2]
When a session calls `/v2` routes or runs the MCP surface, it MUST act as that session under its current mission's grant, dynamically resolving or minting its current or ephemeral mission capability through `POST /v2/missions/self` (or on `POST /v2/missions`) across live session moves.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes

spec[client-program.session-token-durable]
Vapor MUST persist each active session token in the daemon store only as a token id and secret hash across daemon restarts, and MUST revoke it when the session ends.
- status: proposed
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- applies: core
- evidence: test
- critical: yes
