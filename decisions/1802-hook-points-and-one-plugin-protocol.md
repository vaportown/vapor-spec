# 1802. Hook points, and one protocol for plugins

## Status

proposed

## Context

Plugins spoke several formats with different sandbox defaults. A dispatch, such as choosing an offer or a name, needs advice under a deadline and cannot wait for a person, so it cannot be a Decision.

## Decision

Plugins of the current protocol speak one protocol in three tiers (data, process, and lens). In the first vocabulary they advise at hook points and answer named queries, and act on Vapor only through answers, rows, or later effects. A hook point is a named, synchronous place where the daemon asks at most one provider for advice under a deadline and falls back to the built-in answer; the provider is chosen by the nearest scope that names one. This is a new term beside the decision point, which asks several plugins in a fixed order and stays as decision 0207 describes it for the earlier protocol. Everything new runs in a sandbox, and Vapor shows every plugin that runs unconfined; released plugins of the earlier format keep their dispatcher, payloads, and sandbox default.

## Alternatives

- Hook points as Decisions: a dispatch cannot wait for a person.
- Renaming the decision point to hook point: the two ask differently (several plugins in order against one provider), so a rename would change the meaning of the statements that use it.
- Confining released plugins of the earlier format: changes a released format's behaviour.

## Consequences

- `plugin.isolation.sandbox` names the one exception: a released plugin of the earlier format that ran unconfined, shown as unconfined.
- Whether decision points are later retired in favour of hook points is open.
