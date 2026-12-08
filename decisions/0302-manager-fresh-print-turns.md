# 0302. The manager takes fresh, tool-free turns on metered harnesses

## Status

proposed

## Context

Every session Vapor started before this change was an interactive program in a terminal. A manager that sat in one for days would hold a harness, grow its context, and tie the mission to one harness. The owner asks for a manager on a mid-tier model that takes short turns.

## Decision

A manager is one session whose turns are separate non-interactive calls on a mid-tier model, each returning one decision as JSON that matches a schema. A turn has no tools by default, a deadline, and size limits on its input and answer, and it starts without the conversation of any earlier turn. Vapor carries what the manager needs between turns: a wake packet built from mission state, and short notes the manager writes. A manager turn runs only on a harness whose launches Vapor meters, so Antigravity harnesses wait until their launches are metered.

## Alternatives

- A long-lived interactive manager session. It is simple to picture, but it occupies a harness, breaks at the first usage limit, and its turns cannot be held to a limit.
- A manager with tools that runs Vapor commands itself. Each tool call is another model request, and the decision cannot be checked as one object.
- A direct API call with an API key. That sits outside the subscription model Vapor is built around.

## Consequences

Each turn pays for its input with no prompt cache hit, which the interface shows as the manager's share of the mission's fuel. Any harness the manager rule allows can take the next turn. Each provider's non-interactive flags need a live check on a machine before Vapor relies on them there.
