# 0212. Overlapping firings merge by default

## Status

proposed

## Context

The owner's hourly example forbids a second session during a late run and wants the manager to decide afterward. Schedulers commonly drop a skipped firing without telling anyone, so the fact that work was requested is lost.

## Decision

The default overlap policy, `coalesce`, keeps one pending firing with a count and releases it when the target finishes. For a mission's trigger the policy is applied in the mission's wake inbox, which already treats a paused run as open. For any other trigger the evaluator applies it.

## Alternatives

- `skip` loses the fact that work was requested.
- `queue` starts one run per firing, which is the backlog the owner rules out.
- `parallel` breaks the rule that a mission has at most one unsettled run.

## Consequences

The mission's wake inbox holds the pending wake, so the trigger evaluator keeps no second copy for a mission. A mission that needs parallel runs must say so.
