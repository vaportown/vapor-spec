# 0306. Fuel budgets are optional rows, and the default mission starts with daily and weekly budgets

## Status

proposed

## Context

The owner asks for daily and weekly fuel budgets, for fuel assigned to parts of a mission's work, and for budgets that are optional, since fuel is hard to estimate before a first run. The owner also describes a default daily mission with daily and weekly budgets that cap it. Before this change a mission had one continuous allowance that it could run past.

## Decision

A fuel budget is a row with a scope (the mission, one part, the manager, the working sessions, or several missions that share it), a limit, a refill rule (each day, each week, each run, continuous, or never), and a crossing rule. Every budget that covers a session start or manager turn must allow it. A mission that gets the default daily trigger also gets a daily and a weekly fuel budget, as the owner describes (`mission.fuel.default-budgets`). A person can remove them, and a mission works with none. After five runs Vapor suggests limits for the daily and weekly budgets from the mission's own history, as a range. A person can replay a proposed budget over recorded runs and add it on trial, where it records would-be stops and stops nothing, before turning it on. Vapor shows the manager's share of a mission's fuel.

## Alternatives

- No budget on a new mission, measured first. This was the earlier proposal. It contradicts the owner's default daily mission with daily and weekly budgets that cap it, so it is retired.
- Fixed starter budgets on every new mission, whatever its trigger. A number chosen with no evidence either stops useful work or limits nothing.
- Budgets derived from the router's complexity grade. Nothing shows that the grade predicts fuel.
- Rolling 24-hour and 7-day sums. They have no single moment when fuel replenishes, which the owner's text relies on.
- A tree of nested budgets. It is more general and harder to explain than "every budget that covers it must allow it".

## Consequences

The default budgets need starting limits before any run has been measured. Which limits, and whether they stop work from the first run or start on trial, wait on the owner. The suggestion and the replay need measured fuel from the first run. Existing missions convert to a continuous budget without a change of behaviour.
