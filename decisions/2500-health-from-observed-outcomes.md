# 2500. Measure Health from observed outcomes

## Status

proposed

## Context

A person needs to tell whether a session can continue and where time or fuel went. Someone improving Vapor needs to compare builds without confusing a slow client, an unavailable harness, or a person's decision with an installation defect.

## Decision

Describe the observation, its scope, the interval, and the evidence count. Begin with what needs attention. A blocked session outranks a historical percentile. The session explains interruptions. A mission combines its members over their membership intervals. Harness and model describe comparable inference samples. Installation covers delivery, approvals, and switching. Host shows CPU, memory, disk, and other available readings. An aggregate across hosts keeps the contributing host counts, coverage, and observation windows.

Count an approval request once. Show automatic approvals and requests that reached a person, plus unanswered, withdrawn, declined, and technical outcomes when the client distinguishes them. A person answering does not establish that they approved. An escalation does not prove denial. Compare time to a decision separately from time waiting for the person. Report autonomy as the fraction of decided automatic reviews that completed without a person. Show the numerator and denominator, the active mode, and unavailable evidence alongside it.

Use the multi-lane union of observed active working intervals from decision 1011 (`session.stats.active-time`), never terminal idle time or time between terminal repaints. Separate tool activity, model activity, and unclassified work. Pause for requests and person or external waits. Do not infer that the remainder of a turn was inference. Use token counts and matching generation intervals for throughput. Keep provider output distinct from terminal repaint, startup text, and streamed chunks. An unavailable endpoint makes the corresponding duration unavailable.

For an outstanding action within one monotonic clock epoch (superseding decision 1015 and preserving the portable [`fixtures/session-progress`](../fixtures/session-progress/README.md) cases), identify the outstanding action, attempt, expected result witness, applicable deadline, and source of evidence before classifying runnable time as overdue (`health.progress.due-witness`). Count timely runnable time, overdue runnable time, expected person and external waits, and unknown coverage separately within that action and clock epoch (`health.progress.coverage`). On reconnect after an observer gap, resume from a current snapshot while preserving uncertainty over the missing interval and counting repeated observations at most once (`health.progress.reconnect`). Observing an overdue action never by itself authorizes an answer, a model call, a retry, or a permission change (`health.progress.no-effect`).

A dispatch starts at submission. Measure admission, pane creation, wrapper attachment, and first model output separately. A switch starts when a replacement is requested and needs evidence of continuation to count as successful. Separate selection, profile preparation, startup, and resumption where observable. Count failures, interruptions, and unconfirmed outcomes distinctly. Attribute system fuel by the recorded purpose of the debit. Include missing classifications in coverage. Never divide by zero.

Keep development measurements off until enabled locally. Use bounded numeric records, fixed labels, and local identifiers that cannot replay an action. Exclude payloads. Group by the emitting build and client revision where available. Start a fresh window when the build changes and preserve a separate comparison with a compatible previous window. Merge counts and samples before computing percentiles. Compare enough like-for-like observations before tightening a budget. Separate upstream observations from regressions in code Vapor controls. An investigation may preview its scope and evidence before a person starts a session.

## Alternatives

One score hides why something stopped. A request that times out can disappear from successful-only averages. An average of per-session percentages gives a short session the same weight as a long one. Using the time between terminal repaints would overstate confidence in a model's generation speed.

## Consequences

Local Health is independent of product analytics and the routing score. It cannot silently change permissions, spend fuel, or send a diagnostic record elsewhere. No recent samples is an observation gap. It says nothing about whether the system is healthy.
