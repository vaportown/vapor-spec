# 1801. The safe scope for answering automatically

## Status

proposed

## Context

Rules may now answer Decisions, which an earlier design deferred until safe scope rules existed.

## Decision

A rule, a program, or the manager answers a Decision only when its mission holds a grant naming the Decision's kind, at its own stage, in its own scope: the mission's own Decisions, a project section's missions, or any mission on the host for a global rule. Approvals: one simple command, matched by its parsed words in full, answered only by allowing once or passing to the person, never on the fixed floor or in the review mode, with the program stage skipped. Uncertain outcomes of commands that are not repeat-safe: only "it happened" or "leave unknown". Person-only kinds: never. Adding or changing a rule that answers approvals, prompts, routes, limits, or uncertain outcomes is a change to authority.

## Alternatives

- A string prefix on approval requests: a chained command would pass.
- Answering any kind without a grant: an agent-written rule could answer the person's questions.

## Consequences

- The statements of this scope are `grant.decide` and the approval statements of `decisions-and-grants.md`.
