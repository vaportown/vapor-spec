# 0503. Agent edits are proposals, and origin comes from verified credentials

## Status

superseded by 0513

## Context

The owner wants an agent to redesign layout while a person uses the app. A layout that moves under the pointer without consent is disorienting, and an agent can be wrong. Every view mutation needs an authenticated token, and an agent running under the person's operating-system user must not be able to clear `VAPOR_SESSION_TOKEN`, read the local token file, and apply its own UI proposal as the person. At the same time, sandboxed desktop surfaces (Flatpak), cross-VM host apps (Windows paired to WSL 2), and remote devices cannot use same-OS peer-PID checks.

## Decision

A view edit requires a Vapor-issued credential, and the daemon records the edit's origin from verified ingress credentials (decision 0402), never from what the caller claims:

- **Person origin** requires either (1) the host's same-OS `local-token` over the Unix socket or Windows loopback TCP listener combined with OS peer-PID verification proving the caller lies outside every session's process tree, or (2) a cryptographically or OS-isolated paired-surface credential (`2601` Flatpak secret-portal app token, `2602` Windows-to-WSL 2 paired host credential, or `1402` hardware-backed remote device key), which authenticates `person` directly without same-OS peer-PID lookup.
- **Session, plugin, or client-program origin** comes from a session token (or any same-OS request whose peer process lies inside a session's process tree), a plugin token, or a client-program token.

An edit from a session or plugin enters as a proposal unless the person has turned on live edits for that view. Only an authenticated person caller may apply or decline a proposal, turn on live edits, reset a region or page, or delete a view; applying replays the proposal against the current revision. A Field changes only through its person's edits, proposals the person applies, agent edits while live edits are on, or sync from the person's other hosts.

## Alternatives

- Live edits by default. Fastest, and it surprises the person.
- Proposals only. It blocks the owner's "while you use it" case for people who want it.
- Self-declared origin. An agent could apply its own proposal by saying it is the person.
- Trust `local-token` alone without peer-PID verification. A session subprocess running as the same OS user could unset `VAPOR_SESSION_TOKEN`, read `local-token`, and apply its own proposal.

## Consequences

- A proposal store, a preview overlay, and a replay rule.
- Same-OS session subprocesses cannot spoof `person` by reading `local-token`, while Flatpak, WSL 2, and remote paired surfaces authenticate `person` cleanly through their isolated paired credentials.
