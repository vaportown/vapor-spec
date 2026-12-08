# 1308. One visibility rule for agents

## Status

proposed

## Context

Whatever an agent browses or searches in a person's Field goes to that agent's provider. If each store decided on its own what agents may read, a federated read or a search could show what one store forgot to hide.

## Decision

Every person record has one effective visibility for agents, computed from its own fields by the store that keeps it. Every route that lists, searches, counts, or resolves records applies it to a caller with a session token, and answers for a hidden record exactly as for an unknown one. A hidden record has no file in the text tree. Drafts and sent prompts are always hidden, and a record held by another is never more visible than its holder. Each kind's default is set by the change that specifies the kind.

## Alternatives

- Each store filters its own routes. Federated reads and search would leak what one store forgot.
- A permission list for each agent. It asks more of the person than the problem needs, and nothing enforces it against an agent that holds the local token.

## Consequences

- The rule binds every caller with a session token and keeps hidden records out of files readable without a token. It does not stop an agent that reads the local token and calls a route as the person, or reads the daemon's database file; the app's key is what later tells the person's own acts from an agent's.
- One test can build a record of every kind and check every route, and each new kind adds its rows to that test.
