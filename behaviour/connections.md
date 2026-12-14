# Connections

A connection is a credential the person stores on one computer, together with where it may be sent. A session uses it without holding it: by a brokered request, or by a credential helper that a tool already speaks. A connection keeps the credential out of the agent's view and out of Vapor's records. It does not stop a program the agent runs from reading the person's own credential store where the platform allows it. Vapor does not offer this yet; the statements below are the design.

## The connection

spec[connection.value.never-shown]
Vapor MUST NOT print, return, or display a connection's value through any command, route, screen, log, or error after it is added.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.value.local]
A connection's value and fingerprint MUST NOT leave the computer that holds it, and its hosts MUST NOT appear in any placement fact or any field the relay can read.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.destination.protected]
Where a connection may be sent and how it authenticates MUST be stored with its value in the protected store, and MUST change only when the person supplies the value again.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.store.platform-boundary]
Vapor MUST store connection secrets and allowed destination hosts in the platform's native credential store (Keychain on macOS, DPAPI on Windows, and Secret Service on desktop Linux), falling back on unattended headless Linux to an owner-only `0600` sealed file and stating directly that processes running under the same operating-system UID outside a filesystem sandbox can read that file.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core, guides
- evidence: test
- critical: yes

spec[connection.add.person-at-host+2]
Only the person at the computer holding a connection MUST be able to add, edit, rotate, or remove it, verified by hardware presence on macOS and Windows or, on a standalone Linux host, by Unix-socket `SO_PEERCRED` confirming the caller is outside every Vapor-managed session (`not_from_a_session`) paired with direct `/dev/tty` secret entry; Vapor MUST refuse connection mutations from inside any session and from another device.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core, mac
- evidence: test
- critical: yes

spec[connection.fact.name-only]
A host MUST publish at most a connection's name, kind, and ways of use, and nothing for a connection marked private.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.test.no-real-store]
Vapor's tests MUST select their secret store at run time and MUST NOT be able to reach a real platform store.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.honest]
Vapor's public text MUST state that a connection keeps a credential out of the agent's view and Vapor's records, and that it does not stop a program the agent runs from reading the person's store where the platform allows it.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core, guides
- evidence: test

## Grants

spec[connection.use.bound-grant]
Vapor MUST use a connection only within a grant that the person bound to that computer's connection, naming the hosts, methods, and way of use.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.use.none-by-default]
No definition, the global one included, MUST hold a grant to use a connection that the person did not write.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.use.no-self-grant]
A mission MUST NOT add or widen its own grant to use a connection without the person's answer.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.client-program.through-session]
A client program MUST use a connection only through a session it runs, and MUST NOT add a connection or widen a grant.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.use.plugins-and-programs]
A sandboxed plugin or a mission program holding a person-authored grant to a connection MAY issue brokered HTTP effects through the daemon without holding direct network access, while the connection's allowed hostnames MUST remain strictly in the host-local protected store item rather than in portable definitions or published host facts.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[connection.methods.read-default]
A grant to use a connection MUST name its HTTP methods, and Vapor MUST offer only GET and HEAD unless the person adds others.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.ask.first-use]
When a session runs in the ask mode, Vapor MUST ask the person before that session's first use of each connection.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.sensitive.per-use]
Vapor MUST ask the person before each use of a connection the person marked sensitive, in every permission mode.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.reviewer.no-value]
What a harness's reviewer or Vapor's approvals judge sees of a connection's use MUST name the connection and its destination and MUST NOT contain its value.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.revoke.next-check]
A revoked or narrowed grant MUST take effect at the next use, including in a session already running.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

## Brokered requests

spec[connection.request.outside-effect]
A brokered request MUST be recorded as an outside effect whose outcome is a response, a known failure, or unknown.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.request.no-retry]
Vapor MUST NOT send a brokered request again after an unknown outcome unless the person chooses to.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test

spec[connection.request.broker-sets-route]
Vapor MUST set a brokered request's host and every header that carries a credential itself, and MUST accept from a session only headers on a closed list.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.request.exact-hosts]
Vapor MUST send a connection's credential only to exact hosts within both the connection and the grant, MUST NOT follow a redirect to another host with it, and MUST NOT send it through a proxy taken from the environment.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.helper.replaces]
Vapor MUST offer a tool's credential helper for a connection only where the session's launch replaces that tool's list of helpers, so that no other helper answers or stores the credential.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

## Redaction and records

spec[connection.redact.known-value]
Vapor MUST replace a connection's value and its common encodings in everything it writes, summarises, or syncs, and in what it returns to a session.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.redact.daemon-only]
No process but the Vapor daemon MUST hold a connection's plaintext value for redaction.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.redact.no-oracle]
The daemon MUST scrub connection secrets internally on ingest before persisting, indexing, summarizing, syncing, or returning data, and MUST NOT expose any caller-facing route or command that accepts input text and echoes back its redacted form.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

spec[connection.record.content-free]
A record of a connection's use MUST NOT contain the value, the path, headers, or bodies.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes

## Child environments

Vapor never delivers connection secrets through environment variables and scrubs registered secrets from every child environment it spawns.

spec[connection.exposed.named]
Vapor MUST put a connection's value into a session's environment only when the person chose that way of use for that connection and that grant, and MUST tell the person that the session can read it.
- status: retired
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes
- note: Retired by decision 2000: Vapor provides no environment-variable secret delivery into sessions.

spec[connection.inherit.unattended-removed+2]
Once the person registers a secret value in a connection, Vapor MUST scrub any environment variable holding that value in any encoding Vapor redacts from every child process Vapor spawns, and MUST show which interactive and unattended launches lose that variable when the connection is added.
- status: proposed
- source: decisions/2000-connections-keep-credentials-from-sessions.md
- applies: core
- evidence: test
- critical: yes
- note: Files the person keeps, such as a tool's own credential file, are not modified and remain readable by a session where the platform permits it.
