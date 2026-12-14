# 0402. Who asked is derived from verified ingress credentials

## Status

proposed

## Context

Some choices need a person: an offer that bills beyond the plan, or a move to a more costly model set. An agent inside a session can reach local daemon routes on the same host, and an agent that clears `VAPOR_SESSION_TOKEN` from its environment could otherwise read an unguarded file or hit a local socket. At the same time, cross-boundary native surfaces (such as a Flatpak desktop app in its own PID namespace, a Windows desktop app paired with a WSL 2 daemon, or a signed-in remote device over the relay) cannot pass a same-OS peer-PID check on the daemon host without false `403` refusals while sessions are running.

## Decision

The daemon derives who asked (`person`, `agent`, or `vapor`) from verified ingress credentials, never from a field in the request body:

- **Person (same-OS local token).** A request carrying the host's unprivileged `local-token` over the Unix domain socket or Windows loopback TCP listener (decision 2603) counts as the person only when OS peer-process inspection (`SO_PEERCRED`, `LOCAL_PEERPID`, or `GetExtendedTcpTable` plus process creation times) also proves the peer process lies outside every active session's process tree.
- **Person (isolated paired-surface or device credential).** A request authenticated by a cryptographically or OS-isolated paired-surface credential stored outside the host project and session environment (decision 2601 Flatpak secret-portal app token, decision 2602 Windows-to-WSL 2 paired host credential, or decision 1402 hardware-backed remote device key over the relay) authenticates `person` directly without same-OS peer-PID ancestry lookup.
- **Agent.** Any request that carries a session token, a plugin token, or a client-program token, or any same-OS local request whose peer process descends from a session's client.
- **Vapor.** The daemon itself: a rotation at a usage limit, a mission step, or an opted-in background mission grader call.

An offer that bills beyond the plan, and a change that allows one, require a person. An agent's switch cannot move to a more costly model set than the session's last routing decision chose. A mission's limits bind every switch of its sessions, whoever asked. Every routing decision and switch records who asked.

## Alternatives

- **Trust a field in the request.** Any agent can set it.
- **Require same-OS peer-PID checks on every `person` credential.** Breaks Flatpak PID namespaces, Windows-to-WSL 2 cross-VM loopback, and remote paired devices whenever a session is running.
- **Trust the local token file without peer-PID ancestry.** Allows a session child that clears `VAPOR_SESSION_TOKEN` and reads `local-token` to escalate to `person`.

## Consequences

- Windows local callers can authenticate as `person` over loopback TCP when presenting `local-token` from a verified non-session peer process, while unauthenticated or session-descended loopback requests cannot escalate.
- Paired Flatpak, WSL 2, and remote device surfaces store their paired credentials in OS-isolated secret stores outside the host workspace and never hit peer-PID `403` lockouts.
