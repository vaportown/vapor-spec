# 0903. One helper call digests each finished turn

## Status

proposed

## Context

When a turn finishes, Vapor needs three things from the final response: a summary, a classification of how the turn ended, and the questions or open work it leaves for the person. Each must be accurate, because a false needs-you item costs the person attention on every device.

## Decision

Each finished turn gets one model call with a JSON schema, made through the helper runner (decision 0910) at the small tier. The call returns, in one result:

- the `asks` items that wait on or suggest follow-up to the person (explicit questions, pending work, and side notes), each with a quote from the response, a short ask, an answer kind (`choice`, `multi`, `text`, or `approval`), and options where it has them;
- an outcome, one of `done`, `partial`, `asked`, `stuck`, `failed`, or `answered`;
- a needs-you level, one of `none`, `optional`, `implied`, or `asked`;
- a summary of what was asked and what was done;
- the chapter title and summary update, when due (decisions 0913 and 0915).

The schema puts evidence first: each item's quote comes before its ask, and the outcome and level come after the items. Outcomes and levels are described to the model in words, with no numeric scores. Code checks every structural constraint: each quote must occur in the response (`summary.final.quote-verified`), every option must occur in the response (`needs-you.item.options-grounded`), word limits are enforced (`summary.final.limits-enforced`), any extracted item that duplicates an open declared request or Decision is dropped (`needs-you.detected.declared-first`), and secrets are redacted from every model-written string (`summary.final.scrubbed`). Extracted `asks` live on the stored turn digest for inline reply (decision 0906); they do not mint `notifications` rows (decision 1510), never count toward the needs-you badge, and never interrupt the person on another device or wake a mission's manager on their own (`needs-you.detected.no-remote-interrupt`). A turn that ends paused gets no call, because its pause already raises a Decision or open-only notification (`session.turn.pause-notification`).

An evaluation with a pass bar decides whether a change of prompt, schema, or model ships. It weighs precision over recall for questions and pending work.

## Alternatives

- One call per job (summary, classification, extraction). It costs two to three client starts per turn.
- The vendor's citations feature for verified quotes. It cannot be combined with schema-bound output, so quotes are verified in code instead.

## Consequences

- About one helper call per finished turn.
- Field order matters to the result and is tested.
- Tests in CI never start a client: they check the validator against recorded outputs. A run against a live model is a command a person starts with a fuel limit, never CI.
