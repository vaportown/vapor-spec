# 1707. Client programs and session tokens act under durable grants

## Status

proposed

## Context

The owner wants a typed client library so a person's own program can drive missions, approved an MCP surface generated from the command catalogue under the same grant, and approved short-lived tokens exchanged from a secret shown once and stored as a hash. On `/v2` routes, wrapped sessions also authenticate with `vapor-session-*` tokens that must survive a `vapord` restart without storing raw secrets, resolve their current or ephemeral mission cleanly across live session moves (decision 1603), and read `/v2/events` without unauthenticated leakage or bounded-scan cursor starvation.

## Decision

- Every `/v2` vocabulary request is gated by **both** the command catalogue's caller-kind matrix (`who_may_issue(cmd)` for the authenticated principal) and `GrantSet::permits` on the caller's grant. A client program acts under one grant given only by a command the person types on that computer; commands outside the closed allow-list and person-only acts are refused, and `timer.set@1` arms a one-shot timer only (recurring schedules live exclusively on declarative `MissionSchedule` entries).
- A client program starts sessions no wider than its grant and never wider than `reviewed`. It never steers or interrupts a session; its prompts wait for the turn's end. Its starts default to `ask`, it prompts or continues only sessions recorded no wider than `reviewed`, fuel is counted per client program, and the person can see and revoke each client program.
- Client-program secrets are shown once and stored as hashes, exchanged locally for short-lived tokens. Active `vapor-session-*` session tokens persist in SQLite as `(token_id, secret_hash)` across `vapord` restarts and are revoked when the session ends.
- Plain and moved sessions call `POST /v2/missions/self` (or auto-resolve their ephemeral mission on `POST /v2/missions`) to resolve or mint their current mission capability dynamically rather than relying on a static launch-time mission id.
- `GET /v2/events` requires authentication, filters events strictly by `GrantSet` scope, and advances the returned cursor past all scanned watermark rows even when `0` rows match the caller's filter so bounded scans never starve behind out-of-scope traffic. Subscriptions resume from their cursor and report gaps or a new event sequence instead of skipping them.
- Admission is idempotent per issuer and request id. The library never resends a command whose outcome is unknown, connects only to the local daemon, is generated from catalogue fixtures the kernel tests, and is never linked into a program Vapor ships. Vapor never waits on a client program, and one that stops leaves its work running. The MCP surface is generated from the same catalogue and acts under the client program's grant, or as the session it runs in.

## Alternatives

- Keep session tokens only in daemon memory: any `vapord` restart invalidates running wrapped sessions' `/v2` and MCP tokens mid-turn.
- Leave `/v2/events` unauthenticated or advance cursors only on matched rows: leaks event metadata or wedges filtered callers when more than one page of out-of-scope events arrives.
- Letting a client program act with the person's authority, or using a deny-list of commands.

## Consequences

- Restarting `vapord` preserves running sessions' hashed capability tokens, and `POST /v2/missions/self` keeps session grants aligned after `1603` live mission moves.
- The library's name, where it lives, and its licence remain questions for the owner, and nothing is published before they are answered.
