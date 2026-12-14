# 1802. Hook points, and one protocol for plugins

## Status

proposed

## Context

Plugins spoke several formats with different sandbox defaults. A dispatch, such as choosing an offer or a name, needs advice under a deadline and cannot wait for a person, so it cannot be a Decision.

## Decision

Plugins of the current protocol speak one protocol in two tiers (`data` and `process`, decision 1808; the earlier `lens` IPC tier and multi-plugin `decision points` of decision 0207 are superseded). In the current vocabulary, `process` plugins advise at hook points and answer named queries (`plugin.capability.query`), `data` `.vpkg` packages contribute post shapes, `ViewDescription`s, rules, and static bindings, and plugins act on Vapor only through answers, rows, or later effects (`plugin.observe.effects-only`). A hook point is a named, synchronous place where the daemon asks at most one provider for advice under a strict deadline (`plugin.hook.deadline+2`); the provider is chosen by the nearest scope that names one (`plugin.hook.scoped-provider`), and if the plugin does not answer before the deadline, Vapor continues with the built-in answer and denies when the hook point protects a permission. A trigger that a plugin proposes stays disabled until a person enables it, after which it belongs to that person (`plugin.trigger.proposed`). Every plugin runs strictly within the permission scopes the person granted (`plugin.permission.scopes`), and reading trails or answering notifications requires explicit by-name approval from the person (`plugin.permission.never-silent`). Everything new runs in a sandbox (`plugin.sandbox.default+2`, `plugin.isolation.sandbox+2`), released v1 `.ts` view plugins run only in `vapor-plugin-host` under decision 1708 `Profile::ComputeOnly` (never in client binaries), and Vapor shows every legacy plugin that runs unconfined; released process plugins of the earlier format keep their compatibility aliases, dispatcher, payloads, and sandbox default (`naming.compat.plugin-names+2`, `plugin.compat.released-manifests`).

## Alternatives

- Hook points as Decisions: a dispatch cannot wait for a person.
- Keep chaining multiple ordered plugins at synchronous decision points: multiplies latency and ambiguity on every dispatch compared with one scoped hook-point provider under a hard deadline.
- Confining released plugins of the earlier format: changes a released format's behaviour.

## Consequences

- Decision 0207 is superseded by this record, and `plugin.decide.deadline` is renamed to `plugin.hook.deadline+2`.
- `plugin.isolation.sandbox+2` names the one exception: a released plugin of the earlier format that ran unconfined, shown as unconfined.
