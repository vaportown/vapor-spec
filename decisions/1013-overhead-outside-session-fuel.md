# 1013. Helper call fuel is overhead, kept apart from a session's fuel

## Status

proposed

## Context

Vapor makes its own model calls on behalf of a session or a mission: a small tier writes turn summaries and titles, and a medium tier answers mission chat. These helper calls are not sessions (decision 0910). They have no trail and no turn, and they never appear in the session list. They still cost fuel, and the person should be able to see what Vapor spends.

## Decision

Vapor prices helper calls with the same price book as sessions, dated by each call's start (decision 1010), and records the sum as overhead fuel. It keeps `overhead_fuel_micro` on the turn and on the session the calls served.

A session's `fuel_micro` excludes overhead. Overhead appears in no turn bar, session bar, sketch, or comparison (decision 1012). A mission counts the overhead of its sessions and its chat in its fuel, under the part that holds Vapor's own spending, as it counts a grader's.

The reason is stability. A session's fuel measures the work done in it, and it should not change because Vapor summarized the session, or because the person turned summaries off.

## Alternatives

- Add helper calls to session fuel. A session's number would change with Vapor's summary settings, and two equal sessions would compare unequal.
- Leave helper calls unpriced. Vapor's own spending would be invisible, and a mission budget would miss it.

## Consequences

- The session inspector shows overhead beside the session's total.
- A session's fuel equals the fuel figure of its trail.
- Mission budgets include the overhead spent on the mission's behalf.
