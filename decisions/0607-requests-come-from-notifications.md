# 0607. Open requests come from needs-you notifications

## Status

proposed

## Context

A client's own files cannot establish that something is waiting on a person, and at least one client does not persist approvals at all. The notification system makes the needs-you notification the record: an answer is conditional on the notification being unresolved, the first answer wins, and an open notification updates in place when the same need is reported again, so the content a person read can change under the buttons.

## Decision

An open request in a timeline or a session summary comes only from a needs-you notification, never from trail events. Answers go through the notification's answer path, which refuses an answer whose `seen_updated` value no longer matches. A surface disables its answer controls while a shown notification changes, and holds a reading pause before an answer that would approve running a command. A session whose state Vapor cannot tell shows as working, never as needs you.

## Alternatives

- Deriving "needs you" from trail events gives false requests after a restart and misses approvals.
- A request revision owned by vapor-trail-ui duplicates the notification record.

## Consequences

- A session whose notification is missing shows as working.
- The surface rules also protect answers sent to a daemon from before `seen_updated`.
