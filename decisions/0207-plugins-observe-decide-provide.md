# 0207. Plugins observe, decide, and provide

## Status

superseded by 1802

## Context

Today's process plugins mix facts and requests in one manifest list, so an event subscriber cannot veto anything and a capability cannot be observed. TypeScript view plugins are a second system with their own permissions and registry. The owner asks for the plugin seam to be designed in light of triggers.

## Decision

A plugin takes part in three roles, each mediated by the daemon under the scopes the person granted:

- **Observe** an event, after the fact, through a trigger the plugin owns. It uses the same matching, conditions, flow control, firing record, and "why" view as a person's trigger.
- **Decide** at a named decision point, before the fact, in a fixed order (Vapor's own policy, then the person's plugins, then others), under a deadline. A deny wins. On timeout Vapor uses the built-in answer, and denies at a decision point that protects a permission.
- **Provide** a named capability with typed input and output. Capability kinds plug into triggers (`source`, `condition`, `action`), notification delivery (`surface`), webhook endpoints (`verifier`), and views (`query`).

Names are dotted, like event types, and today's names stay accepted as aliases. A trigger that a plugin proposes stays disabled until the person enables it, and then it belongs to the person. Reading trails and answering notifications need the person's approval of that permission by name.

## Alternatives

- Extensions in Vapor's process with full permissions, as Pi runs them. It is the most flexible and assumes the person wrote or trusts every extension, while Vapor plugins can reach trails.
- An MCP-only seam. It covers capabilities and has no decision points.
- A separate plugin dispatcher beside triggers. It duplicates filtering, flow control, overlap, retries, and inspection.

## Consequences

A decision point costs a round trip to another process, so each has a deadline and a budget. The daemon's public API must serve plugins, which also serves agents and scripts. A view can bind to a query a worker computes, and the daemon caches the result so plugin code is never on the drawing path.
