# 0400. The router is a filter, a grader, and a table of rules

## Status

proposed

## Context

The owner describes a grader that answers three questions and a router that reads its answers, chooses the model and harness, and decides whether to use ultra mode. Routers in production in 2026 follow the same shape: a fast grader and a policy. Learned routers are trained on hundreds of thousands of turns, far more than one person's sessions provide.

Today Vapor has three mechanisms called routing: a model choice by work class, terminal placement rules, and harness selection for a lease. They have separate files and commands, and nothing shows a decision before a session starts.

Ultra mode multiplies usage. The keyword classifier that routes today reports no confidence, and turning off its tasteful and complex routing would be a regression.

## Decision

One router serves every session Vapor starts: one-off sessions, mission sessions, manager turns, manual switches, and rotations at a usage limit. It runs in four stages:

1. **Filter.** Remove every offer that cannot run the work now: signed out, limited, on another host, outside a fixed choice, missing an ability, billing beyond the plan without a person's choice, unmetered under a stopping fuel budget, or outside a mission's limits. Keep the reason for each.
2. **Grade.** Answer the three questions (taste, complexity, parallel), each on 0 to 10 with a confidence.
3. **Rules.** A table picks a model set (tasteful, best, or mid-tier), an effort, and ultra mode. Managers use their own rule: mid-tier offers that can run print mode and that Vapor can meter. Ultra mode turns on by itself only from a confident grade by a model grader.
4. **Pick a harness.** Order the eligible offers of the chosen set by provider login headroom and store the rest as the fallback order.

The router decides once per session start, manual switch, or usage limit, and never moves a running session to save cost. At a limit it walks the stored fallback order, filtered again, and steps down to a less costly set when needed, never up. With no candidate, a session outside a mission enters needs you with the reset time. Plugins take part through the decision points for placement, routing, and harness selection, and every plugin answer passes the same filter. Thresholds are configuration and start at values set by hand. A command explains any decision without starting a session.

## Alternatives

- **A learned router now.** One person's data falls short by orders of magnitude.
- **A hosted router.** It cannot see the pool's plans or usage limits.
- **A cascade that retries on a stronger model.** A retry repeats a whole agent session.
- **Require a confident grade for every costlier rule.** The keyword classifier always reports low confidence, so today's tasteful and complex routing would stop.
- **Route again on every prompt.** It loses the prompt cache and forces a context transfer each time.

## Consequences

- Every decision can be explained, overridden, and replayed against a fixture of graded cases.
- Thresholds need tuning by hand until enough routing decisions exist to tune them from data.
- Until Vapor meters Antigravity launches, the manager rule chooses between Opus and Sol.
- A session that drifts into different work stays where it is until a person switches it.
