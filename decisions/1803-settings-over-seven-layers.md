# 1803. Settings over seven layers

## Status

proposed

## Context

Routing, placement, approvals, and limits each had their own file. The owner approved scoped settings with the nearest scope winning, so a mission can be a stable domain with its own routing.

## Decision

Settings resolve over seven layers from farthest to nearest: built-in defaults, the global definition, the session's project section in the global definition, the mission's definition, its child template, the start's arguments, and the session's own overrides; the last three are the session scope. Objects merge key by key, a pinned harness and model replace as one value, other values replace whole, empty values are refused at save, and fuel budgets are collected from every scope. Every resolved value names the layer that supplied it. A table gives each key its type, default, allowed scopes, and when a change is wider; the comparison fails closed. A self-change that raises a spend-bearing setting, or sets one that was unset, waits for the person. Routing reads the resolved settings, records which scope set each one, and applies a change from the session's next launch decision, never to a turn in progress. The earlier files are read once to seed the global definition and never written.

## Alternatives

- A project document per project: a fourth document kind to sync and version.
- Pinning every scope: a change to global routing would need every mission moved.

## Consequences

- The resolver is a pure function with no store and no clock.
