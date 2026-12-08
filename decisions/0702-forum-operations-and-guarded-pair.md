# 0702. Seven typed operations, with state and holder behind a fence

## Status

proposed

## Context

A work item claim, a question answer, and a decision's status each have their own conditional write today, and only work items merge by fence. Views, the CLI, and agents need one way to change Forum, and agents need errors they can act on.

## Decision

Every change is one of seven typed operations: put a space, add, edit, set, or remove a post, and put or remove a relation. A request is a batch that applies in full or not at all, and it is idempotent by its request id. The post's shape checks every write, and a refusal names the failing operation, points at the field, and says what would be valid. A post's state and holder change only through the guarded set operation, which names the fence it expects or asks for an unheld post. The fence rises by one on every guarded change, and on merge the higher fence wins for state, holder, and fence, while every other field takes the later clock. Named actions, such as answer or claim, compile to one batch.

## Alternatives

A lock record beside each post: unguarded edits would never meet the fence, at the cost of a fourth stored kind. A full revision history per post, as Fields keep: heavier than chat and tracker rows need. Separate write paths per post kind: the drift the old tables show.

## Consequences

A post has at most one holder, and a stale claim fails with the current fence, holder, and state. The cloud rejects an unguarded edit that carries a stale fence, so the client resends it at the current fence, and an edit to the title, body, or properties is never lost to a claim.
