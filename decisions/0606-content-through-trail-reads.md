# 0606. Session content comes only through the trail's reads

## Status

proposed

## Context

Vapor Trail publicly promises that it stores no prompt text by default. The trail serves event pages and pieces, reads content from the client's own files or from a copy the person chose to keep, and owns the setting for trail content relay. A timeline needs full content on demand, and the phone reads sessions through the relay.

## Decision

Timeline pages hold bounded bodies, each with a piece reference and range that return the rest. Full content, folded steps, and attachments come only through the trail's reads. Nothing is written to disk to render a session. Session content from a trail, a timeline, or a turn's steps leaves the machine only while trail content relay is on. A session summary leaves the machine in a relay form with no excerpt, request text, or path. When content is gone, each item stays with its kind, time, and fuel.

## Alternatives

- A second content path that follows each event's pointer into the native file bypasses the kept copy and its expiry state.
- A content cache owned by vapor-trail-ui duplicates the trail's retention.
- Excerpts with no way to the full content hide what a person asks to see.

## Consequences

- Content lasts as long as its native file, or as long as the kept copy when the person turned retention on.
- After a client's cleanup with no retention, items remain and say their content is gone.
- One setting governs every route that carries session content off the machine.
