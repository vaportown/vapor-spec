# 1802. Hook points, and one protocol for plugins

## Status

proposed

## Context

"Decision point" and "Decision" would name two different things. Plugins spoke several formats with different sandbox defaults.

## Decision

"Decision point" is renamed "hook point": a named, synchronous place where the daemon asks at most one provider for advice under a deadline. A hook point is not a Decision, because a Decision may wait for a person and a dispatch cannot. Plugins speak one protocol in three tiers (data, process, and lens); in the first vocabulary they advise at hook points and answer named queries, and act on Vapor only through answers, rows, or later effects. The provider of a hook point is chosen by the nearest scope that names one. Everything new runs in a sandbox, and Vapor shows every plugin that runs unconfined; released plugins of the earlier format keep their dispatcher, payloads, and sandbox default.

## Alternatives

- Hook points as Decisions: a dispatch cannot wait for a person.
- Confining released plugins of the earlier format: changes a released format's behaviour.

## Consequences

- Statements that said "decision point" read "hook point" with the same meaning.
