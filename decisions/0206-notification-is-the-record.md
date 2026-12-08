# 0206. A notification is the record, and deliveries are its showings

## Status

proposed

## Context

The owner wants one notification system: needs that are detected or declared reach the interfaces and the triggers. Today the Mac app and the cloud each decide what to announce from fixed lists with their own cooldowns, Vapor Browser has its own "needs you" list, and no interface can answer a request for another.

## Decision

A notification is one durable record with a stable key, a kind (`needs_you`, `report`, or `problem`), and a lifecycle: open, acknowledged, snoozed, resolved. A second report with the same key updates the open record. Each showing on one interface and device is a delivery. Every change appends a `notification.` event, so triggers see notifications like any other event.

A "needs you" notification carries the request: the answers, which interfaces may give each one, and the answer path back to the asker. One answer path invokes a plugin's declared action, so a question kept in Forum and any other plugin's records use the same route. The first answer wins, and an answer may state the version the person saw, so a changed request refuses it. The inbox and the needs-you count are queries over open records, so every interface agrees and no rule can hide an open request. Interruptions are the actions of built-in triggers that a person can list, disable, and copy, including the one that tells a mission's manager.

Vapor Browser posts each handoff as a needs-you notification and keeps the answer in the browser. A private tab's record carries no message, page, or sign-in. A push to a phone carries no agent-written text unless the person turns that on.

## Alternatives

- A notification as one delivery to one surface. It needs a second noun for the thing a person acknowledges, snoozes, and answers.
- A separate request table beside notifications. It gives two lifecycles to keep in step for one need.
- A separate rule table for notification routing. It is a second rule system with its own editor.
- Route the inbox through triggers too. One disabled trigger could hide a pending request.

## Consequences

Acknowledge, snooze, and resolve apply on every interface at once. Reports and problems reuse the same table with no request. The Mac app's fixed cooldowns and the cloud's push rules give way to record-driven delivery and stay in place for older hosts. Notification text is stored on the person's machine, and resolved bodies are removed after a retention period.
