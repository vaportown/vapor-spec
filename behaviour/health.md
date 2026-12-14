# Health

Health records observed progress, interruptions, autonomy, resource use, and reliability across sessions, missions, harnesses, installations, and hosts. Readings distinguish observed outcomes from missing coverage, compose session and mission working time over multi-lane active-work unions rather than terminal idle time, and remain independent of telemetry and routing grades.

## Observations, autonomy, and active intervals

spec[health.scope.denominated]
Every Health reading MUST state its scope (session, mission, harness, installation, or host), observation window, and sample or host count, ranking blocked or overdue work ahead of historical percentiles and treating zero recent samples as an observation gap rather than healthy operation.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail, ui, mac, windows, linux, ios, android, tui
- evidence: test

spec[health.autonomy.decided-reviews]
Autonomy MUST be reported as the share of decided automatic approval reviews resolved without involving a person, shown alongside its numerator, denominator, active approvals mode, and unavailable evidence, counting each approval request once and measuring decision latency separately from time waiting on the person.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail, ui, mac, windows, linux, ios, android, tui
- evidence: test

spec[health.intervals.active-union]
Session and mission Health durations MUST compose over the union of multi-lane active working intervals (`session.stats.active-time`), separating observed tool activity, model generation intervals, and unclassified work rather than inferring stall or throughput from terminal repaint or terminal idle time.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test

spec[health.lifecycle.stages]
Installation Health MUST measure dispatch stages (submission, admission, pane or wrapper attachment, and first model output) and switch stages separately, counting a switch as successful only with evidence of continuation and never dividing by zero.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test

spec[health.local.bounded-records]
Local development Health measurements MUST remain off until enabled on the host, store only bounded numeric records and fixed labels without prompts or replayable payloads, start a fresh window on build changes, and remain independent of telemetry and routing grades.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test
- critical: yes

## Outstanding actions and waiting

spec[health.progress.due-witness]
Vapor MUST identify the outstanding action, attempt, expected result, applicable deadline, and source of evidence before classifying its runnable time as overdue.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test
- was: session.progress.due-witness

spec[health.progress.coverage]
Vapor MUST count known runnable time, overdue runnable time, expected person and external waits, and unknown coverage separately, scoped to the same action and monotonic clock epoch.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test
- was: session.progress.coverage

spec[health.progress.reconnect]
A reader MUST use a current observation to resume after a gap, preserve uncertainty about the missing interval, and count a repeated observation at most once.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test
- was: session.progress.reconnect

spec[health.progress.no-effect]
Observing an overdue action MUST NOT itself authorize an answer, another model call, a retry, or a change to session permissions.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test
- critical: yes
- was: session.progress.no-effect
