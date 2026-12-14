# 0100. The trail id comes from the session id held at start

## Status

proposed

## Context

No id joins the daemon's records to the trail index today, and today's session id is not unique across hosts. A mission session can span several launches, and a mission's manager is one session of many short print-mode turns with no wrapper. A release that gives each session one id changes the id form of new sessions. The child process needs its trail id at spawn, with or without a running daemon, and other components, Forum first, need to compute a trail id before the trail store exists.

## Decision

A trail id is `tr_` plus 128 bits of a hash over the host id and the session id (`VAPOR_SESSION_ID`, the sole session-identity environment variable; legacy `VAPOR_AGENT_SESSION_ID` is not exported) the wrapper held when the session started. A session found on disk that Vapor did not start hashes its client and root native session id instead. The id is stored with the session's record and never recomputed: later launches, manager turns, and every reader take the stored value. The daemon maps any id of a session it is shown (the record id, an older wrapper's id, or a trail alias) to the trail id, so every route and command that takes a trail id also takes a session id. When a found trail later proves to be part of a session's trail, its id becomes an alias. The function lives in the pure trail crate, which ships before the store.

## Alternatives

- Reuse the session id. It is not unique across hosts and does not exist for found sessions.
- Hash the wrapper's process id or the launch id. Every continuation launch and every manager turn would start a new trail.
- A random id minted by the daemon. It needs a round trip before spawn and a lookup table to stay idempotent.
- Recompute the id from the current record id on each read. Trails of sessions started before the one-id release would change id.

## Consequences

The wrapper and the daemon agree on the id without exchanging messages. The id says nothing about time, so lists sort by a stored timestamp. An alias table exists from the first version. Forum can compute and store trail ids before the trail store ships.
