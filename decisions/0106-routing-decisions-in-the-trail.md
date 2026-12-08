# 0106. Routing decisions are stored in the trail

## Status

proposed

## Context

The owner wants routing decisions stored as part of the trail, so they can combine with other trail data to improve routing. The router fixes a decision's fields: the grades, the offers considered, the rule, the choice, and the plan note. A plan note is built from the grades of a prompt, and some graders add free-text reasons. Before the trail store exists, the router writes decisions into a table of its own.

## Decision

Each routing decision is one `routing` trail event in the trail of the session it routed, whose body is the router's decision unchanged. What the client later reports (the model that answered, the effort, and in ultra mode the agents it ran) attaches by decision id, and so do outcomes, each naming who recorded it. By default the plan note is kept as a hash and a length, and its text only at the `messages` level and above. A template-built note can be rendered again from the decision and checked against its hash. The router's interim rows are imported once, keyed by decision id, and the old table stops receiving writes without losing its rows.

## Alternatives

- Store the plan note text at every content level. Every decision is auditable word for word, and the default store then holds text derived from a prompt.
- Keep decisions in the router's own table and link them by id. An exported trail would then lack them, and the decisions would not be part of the trail.

## Consequences

Dataset rows join each decision with the fuel and outcome that followed, which makes every estimate checkable. At the default level a grader's free-text reasons are lost after the session. Whether the plan note text belongs in the default store is an open choice for the owner.
