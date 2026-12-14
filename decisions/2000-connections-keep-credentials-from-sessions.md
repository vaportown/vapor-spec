# 2000. Connections keep credentials from sessions

## Status

proposed

## Context

The owner approved a credential broker so that a session never holds a secret. Without a broker, a session can read credentials in its environment, repeat them into a transcript or a commit, or follow injected text to send them elsewhere. Exposing a caller-facing `/v2/redact` endpoint that echoes scrubbed input back to callers would also create a redaction oracle for probing stored secret prefixes. Vapor runs sessions under the same operating-system UID as the person's credential stores, so it can keep a credential out of spawned child environments, agent views, and its own records, while stating the same-UID boundary directly on each platform.

## Decision

- **Host-local native credential storage and boundary.** A connection is stored on one computer with its allowed destination hosts and authentication scheme in the platform's native credential store (macOS Keychain, Windows DPAPI, and Linux Secret Service, falling back on unattended headless Linux to an owner-only `0600` sealed file). It is never shown again, never synced, and never named with its allowed hosts in portable definitions, placement facts, or any field the relay can read (`connection.fact.name-only`). Public documentation states the `0600` headless Linux same-UID boundary alongside same-user platform store access.
- **At-host mutation presence and standalone Linux CLI support.** Only the person at the computer holding a connection may add, edit, rotate, or remove it (`connection.add.person-at-host+2`). Mutations require hardware presence on macOS and Windows, and on standalone Linux permit at-host CLI mutations over the local Unix socket when `SO_PEERCRED` confirms the caller is outside every Vapor-managed session tree (`not_from_a_session`) and the secret is read directly from `/dev/tty`. Mutations from inside any session or from another device are refused.
- **Grants for sessions, sandboxed plugins, and mission programs.** A session, a sandboxed plugin, or a mission program uses a connection only within a grant the person authored for that computer's connection (`connection.use.bound-grant`, `connection.use.plugins-and-programs`). Sandboxed plugins and compute-only mission programs issue brokered HTTP `Effect`s through the daemon without direct network access, while the connection's allowed hostnames remain strictly in the host-local protected store item rather than in portable definitions. No definition holds such a grant unless the person wrote it, a mission cannot widen its own, and a client program uses a connection only through a session it runs. `GET` and `HEAD` are offered by default.
- **No environment-variable secret delivery and universal child scrubbing.** Vapor provides no environment-variable secret delivery mode (`connection.exposed.named` is retired). Once a secret value is registered in a connection, Vapor scrubs any environment variable holding that value (or its redacted encodings) from every child process Vapor spawns, interactive and unattended alike, showing affected launches when the connection is added (`connection.inherit.unattended-removed+2`).
- **Exact-host brokered requests and isolated helpers.** A brokered request goes only to exact hosts permitted by the host-local connection item and the grant, with host and credential headers set by Vapor, no redirect to another host, and no proxy from the environment. It is an outside effect and is never retried automatically after an unknown outcome. A tool's credential helper is offered only where the launch replaces the tool's helper list.
- **Daemon-internal ingest scrubbing without a redaction oracle.** The daemon alone holds connection values in memory for redaction and scrubs them (and their common encodings) internally on ingest before persisting, indexing, summarizing, syncing, or returning data to a session. Vapor exposes no caller-facing `/v2/redact` echo route (`connection.redact.no-oracle`). A record of a connection's use holds no value, path, headers, or bodies.

## Alternatives

- **An intercepting TLS proxy for every request.** Wider reach, but requires installing a trusted root certificate and inspects unrelated traffic.
- **Optional environment-variable secret delivery (`connection.exposed.named`).** Rejected and retired because placing the secret into the session's environment hands plaintext credentials back to the agent and subprocesses.
- **A caller-facing `/v2/redact` echo endpoint.** Rejected because callers could submit candidate substrings to test whether a secret matches.

## Consequences

- Registered connection secrets are scrubbed from every Vapor-spawned child environment and redacted internally on ingest without exposing an oracle route.
- Sandboxed plugins and mission programs can execute person-granted brokered HTTP effects without holding raw credentials, network sockets, or destination host lists in portable definitions.
- Unattended headless Linux hosts without Secret Service store connections in an owner-only `0600` sealed file, and Vapor's documentation states that non-sandboxed same-UID processes can read files owned by that UID.
