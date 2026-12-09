# 1508. Grants only narrow

## Status

proposed

## Context

A mission's sessions, programs, and child missions act on the person's behalf. The owner approved that authority only narrows and that sessions see each other only by grant.

## Decision

A grant names command families, a record scope, and where relevant harnesses, paths, fuel, and an expiry. The grants of a session, a program, or a child mission are contained in its mission's. Every effect from a rule, a program, or a manager is checked against the mission's grants before it runs, which is enforced because those handlers have no other way to act. Answering a Decision automatically needs a grant naming its kind, and only the person can grant it for approvals and uncertain outcomes. A Vapor command run inside an agent's session acts as that session, and acts reserved to the person are refused there. This is attribution and a checked default path, not prevention against a process that strips its environment, and path grants are handed to the harness and recorded rather than enforced by Vapor. Vapor's public text says so.

## Alternatives

- Requiring a separate token for each session before anything else ships: delays every slice, and the acting-session rule covers the normal path.

## Consequences

- The honest limit is part of the product's own description.
