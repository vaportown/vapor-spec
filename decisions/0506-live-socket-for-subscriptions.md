# 0506. One live socket carries every query subscription

## Status

proposed

## Context

Fields update live, and the session timeline streams text as it arrives. The first event socket broadcasts everything, ignores frames from subscribers, and resyncs by snapshot, so a subscribe frame sent to an older daemon would vanish with no answer. The events design adds a cursor stream of log events, which would make every surface fold raw events into views.

## Decision

One multiplexed WebSocket at `/v2/subscriptions` carries every live named-query subscription in the suite (`ui.query.one-socket+2`). The connection authenticates once at HTTP upgrade with the caller's principal token. Individual `Subscribe` frames may supply an optional `grant_id` strictly to narrow the principal's authority to one mission or scope; a subscription frame never widens the socket principal's permissions. Whenever a `grant_id` or mission scope expires or is revoked, the daemon evicts affected subscriptions immediately in-stream with a typed revocation close frame without dropping unrelated subscriptions on the same socket.

A subscription receives an initial snapshot, then ordered changes stamped with the event log position. A change is a JSON Patch by default, or a typed delta that the query declares, such as timeline text appends. An active subscription accepts in-place `Update` frames with revised query arguments (such as scrolling viewport ranges or filter limits) under the same subscription ID, sending incremental diffs or a replacement snapshot without tearing down the subscription or blanking drawn cells. When a subscriber falls behind, the daemon drops its pending changes and sends a fresh snapshot. On an offline mobile or local replica (`SurfaceReplica`), subscribing to or reading a host-only query returns a typed `OfflineHostRequired` state immediately rather than hanging or returning empty rows.

Every `/v2` view route and `/v2/subscriptions` upgrade enforces transport-specific origin and host checks (`HostRule`, `ui.local.origin-check+2`): reject any request carrying a browser `Origin` header or a `Sec-Fetch-Site` value other than `none` across all transports; require the exact bound loopback address and port in `Host` on loopback TCP; allow an absent or loopback `Host` header on Unix domain sockets; and require authenticated Relay or Remote framing on tunnelled connections. An older daemon answers 404, and the surface falls back to timed reads.

## Alternatives

- Frames on the first event socket. Older daemons drop them silently.
- Surfaces fold raw events from the event stream. Every surface would reimplement every projection.
- Server-sent events per query. One connection per widget.
- JSON Patch only. A streamed answer would resend its text on every token.

## Consequences

- The daemon keeps the last result per subscription. Recompute and diff is the first implementation, under a budget.
- Update rates and subscriptions per connection are capped.
- Session views and Forum views subscribe on the same socket, so no surface keeps two subscription paths.
