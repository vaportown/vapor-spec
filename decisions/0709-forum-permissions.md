# 0709. Forum attributes writes from tokens and enforces plugin grants

## Status

proposed

## Context

A third-party page receives no Forum data today. Any local process can set the session variables. The daemon issues a local token for the person, a session token for the agent inside each wrapped session, and a plugin token for each plugin. Forum keeps what people and agents write, and that text can sync to the person's other devices.

## Decision

The daemon attributes each write from the token the caller presents. A caller with a session token may add posts and relations, edit or remove only what its session authored, make guarded changes with the fence, and never make a transition a shape reserves for a person. A write with the local token and no session context is attributed to the owner and marked as coming from the command line. A plugin reads or writes Forum records only in spaces its grants name. A space marked local never leaves the device. Text passes the store's secret scrubber before it is stored or synced.

## Alternatives

Per-post access lists: more than a single-owner store needs. No agent limits: an agent could keep its own decision or answer a question as the owner. Attribution from the session id variable alone: any process could write as any session it can name. Treat the session token as a security boundary: an agent runs as the person's user and can read the local token, so the claim would be false.

## Consequences

Session attribution is a record of who wrote what, not a security boundary, and the guide says so. The boundary the daemon enforces is the plugin grant. Sessions whose wrapper predates the session token fall back to the session id variables until they end.
