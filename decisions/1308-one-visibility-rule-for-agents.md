# 1308. One visibility rule for agents

## Status

proposed

## Context

Whatever an agent browses or searches in a person's Field goes to that agent's provider. If each store decided on its own what agents may read, a federated read or a search could show what one store forgot to hide.

## Decision

Every record in a person's Field has one effective visibility for agents, computed from its own fields by the store that keeps it. Every route that lists, searches, counts, or resolves records applies it to a caller with a session token or a plugin token, and answers for a hidden record exactly as for an unknown one. The local token is the person's own and is not bound. A hidden record does not appear in the text tree. Sessions, trails, missions, and Forum posts outside a local space are visible by default, and each later kind's default is set by the change that specifies it. A draft is never shown to an agent, nor the person's own list of drafts and sent prompts. A sent prompt is part of the trail it was sent to and is shown only there, under that trail's visibility, so a recap still carries its prompts and a Forum post sent as a prompt stays a post. A record inside another is never more visible than the record that contains it.

## Alternatives

- Each store filters its own routes. Federated reads and search would leak what one store forgot.
- A permission list for each agent. It asks more of the person than the problem needs, and nothing enforces it against an agent that holds the local token.

## Consequences

- The rule binds every caller with a session token or a plugin token and keeps hidden records out of files readable without a token. It does not stop an agent that reads the local token and calls a route as the person, or reads the daemon's database file; the app's key is what later tells the person's own acts from an agent's.
- One test can build a record of every kind and check every route, and each new kind adds its rows to that test.
