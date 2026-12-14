# 0306. Fuel budgets are optional rows, and the default mission starts with daily and weekly budgets

## Status

proposed

## Context

The owner asks for daily and weekly fuel budgets, for fuel assigned to parts of a mission's work, and for budgets that are optional, since fuel is hard to estimate before a first run. The owner also describes a default daily mission with daily and weekly budgets that cap it. Before this change a mission had one continuous allowance that it could run past.

## Decision

A fuel budget is a row with a scope (the mission, one part, the manager, the working sessions, or several missions that share it), a limit, a refill rule (each day, each week, each run, continuous, or never), and a crossing rule. Every budget that covers a session start or manager turn must allow it, and every active budget binds (`mission.fuel.stop`); there is no non-stopping trial budget mode. A mission that gets the default daily trigger also gets a daily and a weekly fuel budget (`mission.fuel.default-budgets`). A person can remove or tune them at any time, and a mission works with none. After five runs Vapor suggests limits for the daily and weekly budgets from the mission's measured history as a range, and a person can replay a proposed budget over recorded history before saving it. Vapor shows the manager's share of a mission's fuel (`manager.fuel.share-shown`).

## Alternatives

- No budget on a new mission, measured first. It contradicts the owner's default daily mission with daily and weekly budgets that cap it, so it is retired.
- Trial fuel budgets that record stops without stopping work. Rejected so every saved fuel budget enforces `mission.fuel.stop` without silent exceptions.
- Fixed starter budgets on every new mission, whatever its trigger. A number chosen with no evidence either stops useful work or limits nothing.
- Budgets derived from the router's complexity grade. Nothing shows that the grade predicts fuel.
- Rolling 24-hour and 7-day sums. They have no single moment when fuel replenishes.
- A tree of nested budgets. Every covering budget allowing the start expresses the same limit without nesting rules.

## Consequences

The default budgets need starting limits before any history has been measured. Suggestion and replay read measured fuel from recorded trails and helper receipts. `fuel.budget.trial` is retired.
