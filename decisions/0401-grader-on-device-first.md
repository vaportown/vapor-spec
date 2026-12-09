# 0401. Grade on the device first, then inside the pool

## Status

superseded by 0912

## Context

A grader call on every session start adds latency and may cost usage. The Mac app already serves an on-device decision scorer that returns a probability per candidate and that nothing calls today. A small model on a harness in the pool can answer the same questions in a few seconds. Prompt text is private, and a session can be fixed to one provider.

## Decision

Graders are tried in order:

1. The on-device scorer: no fuel, no usage, and nothing leaves the machine.
2. A small model on a harness in the pool, in one print-mode call with a schema.
3. The keyword classifier, which always answers.

Grading has a deadline. When grading fails or the deadline passes, the router starts the session with the default rule and records that grading did not finish. Prompt text goes only to the device or to a harness in the pool, and never to another provider when the session is fixed to one. A grader's fuel is recorded in the routing decision and, in a mission, counts toward the mission's fuel.

## Alternatives

- **A hosted decision model over an API.** Better structured output, but a new key and a bill outside the plans the pool already holds.
- **Always a harness in the pool.** Seconds of latency and usage on every start.
- **Keywords only.** No parallel grade, and English only.

## Consequences

- Grades differ in quality by machine: probabilities where the scorer runs, labels elsewhere. The routing decision names the grader, so the difference can be measured.
- A session start never fails because a grader failed.
- "Nothing leaves the machine" here means that no prompt text leaves the host. Decision 1400 adds telemetry, which carries no prompt text, so the promise holds.
