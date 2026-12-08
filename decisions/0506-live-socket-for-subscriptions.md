# 0506. One live socket carries every query subscription

## Status

proposed

## Context

Fields update live, and the session timeline streams text as it arrives. The first event socket broadcasts everything, ignores frames from subscribers, and resyncs by snapshot, so a subscribe frame sent to an older daemon would vanish with no answer. The events design adds a cursor stream of log events, which would make every surface fold raw events into views.

## Decision

A new socket under the `/v2` routes carries every query subscription in the suite. A subscription receives a snapshot, then ordered changes stamped with the event log position. A change is a JSON Patch by default, or a typed kind that the query declares, such as the timeline's text appends. When a subscriber falls behind, the daemon drops its pending changes and sends a fresh snapshot.

The socket applies the same page guard as every other `/v2` route: it refuses a browser origin and a host name other than the loopback address and port. An older daemon answers 404, and the surface falls back to timed reads.

## Alternatives

- Frames on the first event socket. Older daemons drop them silently.
- Surfaces fold raw events from the event stream. Every surface would reimplement every projection.
- Server-sent events per query. One connection per widget.
- JSON Patch only. A streamed answer would resend its text on every token.

## Consequences

- The daemon keeps the last result per subscription. Recompute and diff is the first implementation, under a budget.
- Update rates and subscriptions per connection are capped.
- Session views and Forum views subscribe on the same socket, so no surface keeps two subscription paths.
