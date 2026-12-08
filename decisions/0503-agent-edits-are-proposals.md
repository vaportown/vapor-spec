# 0503. Agent edits are proposals, and origin comes from the token

## Status

proposed

## Context

The owner wants an agent to redesign layout while a person uses the app. A layout that moves under the pointer without consent is disorienting, and an agent can be wrong. Today every loopback caller has the person's power, because the default listener needs no token. The events and plugins design issues tokens: the person's local token in a file readable only by the person's user, a wrapper token, a session token exported to each wrapped session's client, and a plugin token.

## Decision

A view edit needs one of those tokens, and the daemon records the edit's origin from the token, never from what the caller says. The local token is the person. A session token is that session's agent, and a plugin token is that plugin.

An edit under a session or plugin token enters as a proposal unless the person has turned on live edits for that view. A person applies or declines a proposal, and applying replays it on the current revision. Under a session or plugin token, the daemon refuses to apply a proposal, turn on live edits, reset a region or page, or delete a view. A Field changes only through its owner's edits, proposals its owner applies, agent edits while live edits are on, or sync from its owner's other hosts.

## Alternatives

- Live edits by default. Fastest, and it surprises the person.
- Proposals only. It blocks the owner's "while you use it" case for people who want it.
- Self-declared origin. An agent could apply its own proposal by saying it is the person.
- Writes with no token count as the person. An agent that dropped its session token would act as the person without reading any file.

## Consequences

- A proposal store, a preview overlay, and a replay rule.
- View routes depend on the token and page guard work of the events and plugins design.
- An agent that reads the person's local token file acts as the person. The trust boundary is the person's operating system user, and the statements claim no more.
