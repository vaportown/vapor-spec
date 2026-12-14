# 0302. The manager takes fresh, tool-free turns on metered harnesses

## Status

proposed

## Context

Every session Vapor started before this change was an interactive program in a terminal. A manager that sat in one for days would hold a harness, grow its context, and tie the mission to one harness. The owner asks for a manager on a mid-tier model that takes short turns.

## Decision

A manager runs as stateless, tool-free helper calls on a mid-tier model (`helper.not-a-session`, `helper.no-tools`), each returning one structured JSON decision matching the mission's schema. A manager turn has no terminal, no tools, a deadline, and size limits on its input and answer; it carries over no conversation from earlier turns and creates no session record or session id in any trail. Vapor supplies a wake packet built from mission state and short manager notes stored in mission tables, and runs manager calls only on harnesses whose usage Vapor meters. Fuel from each manager helper receipt is measured and debited against the mission's covering fuel budgets (`manager.fuel.counted`).

## Alternatives

- A long-lived interactive manager session. It occupies a harness, breaks at the first usage limit, and cannot hold turns to fixed input and time limits.
- A manager with tools that runs Vapor commands itself. Each tool call adds another model request, and the output cannot be validated as one decision object.
- Giving the manager a persistent session id in a trail. Helper turns are derived orchestration overhead rather than a user-visible session conversation.
- A direct API call with an API key. That sits outside the subscription pool Vapor routes over.

## Consequences

Each manager turn pays for its input without a persistent conversation cache, and surfaces report the manager's share of the mission's fuel (`manager.fuel.share-shown`). Any eligible mid-tier harness can serve the next manager turn, and every effect synthesized from a manager turn keeps `Origin::Manager` in the mission kernel (decision 0304).
