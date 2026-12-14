# 1313. Retire the web Forum plan

## Status

accepted

## Context

Decisions 1305 and 1306 planned a separate public web Forum on vapor.town for subscribers to post feature requests, topics, and bug reports. That design adds a separate server-side store, web renderer, moderation surface, and passkey-verified public posting flow that are unrelated to a person's local Forum and Field.

## Decision

Remove the web Forum from the Vapor specification. Forum stays a personal Field view over a person's own synced records. Gathering feedback from a small group can use a custom Field app shared with that group instead of a public forum on vapor.town.

## Alternatives

- Keep the planned web Forum on vapor.town with a separate store and passkey-verified posting. It duplicates forum infrastructure for an unrelated public audience.

## Consequences

- Decisions 1305 and 1306 are superseded by this record.
- Every `forum.web.*` statement in `behaviour/forum.md` is retired.
- The proposed `web Forum` glossary term is removed, and `field.excludes.others` no longer references web Forum posts.
- Vapor Pro covers the relay, push notifications, and sync without a web Forum entitlement.
