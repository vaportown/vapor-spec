# 0903. One helper call digests each finished turn

## Status

proposed

## Context

When a turn finishes, the owner asked for three things from the final response: a summary, a classification of how the turn ended, and the questions or open work it leaves for the person. Each must be accurate, because a false needs-you item costs the person attention on every device.

## Decision

Each finished turn gets one model call with a JSON schema, made through the helper runner (decision 0910) at the small tier. The call returns, in one result:

- the items that wait on the person, each with a quote from the response, a short ask, an answer kind (`choice`, `multi`, `text`, or `approval`), and options where it has them;
- an outcome, one of `done`, `partial`, `asked`, `stuck`, `failed`, or `answered`;
- a needs-you level, one of `none`, `optional`, `implied`, or `asked`;
- a one-line restatement of what the person asked, and a summary of what was asked and what was done;
- the title and session summary, when one is due (decision 0907).

The schema puts evidence first: each item's quote comes before its ask, and the outcome and level come after the items. Outcomes and levels are described to the model in words, with no numeric scores. Code checks everything it can: each quote must occur in the response, options must occur too, limits are counted, and secrets are redacted from every model-written string. A turn that ends paused gets no call, because its pause is already the needs-you record.

An evaluation with a pass bar decides whether a change of prompt, schema, or model ships. It weighs precision over recall for questions and pending work.

## Alternatives

- One call per job (summary, classification, extraction). It costs two to three client starts per turn.
- The vendor's citations feature for verified quotes. It cannot be combined with schema-bound output, so quotes are verified in code instead.

## Consequences

- About one helper call per finished turn.
- Field order matters to the result and is tested.
- Tests in CI never start a client: they check the validator against recorded outputs. A run against a live model is a command a person starts with a fuel limit, never CI.
