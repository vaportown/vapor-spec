# 0210. Triggers are stored records

## Status

proposed

## Context

Triggers are edited by people, by managers, by plugins, and from a phone, and they hold state (debounce, expiry, fire limits).

## Decision

Triggers are rows with revisions, written through idempotent commands like missions. `vapor trigger apply` and `export` move them to and from TOML files.

## Alternatives

- Files in the configuration folder as the truth, rescanned like plugins today. They are friendly to version control, and cannot carry revisions, ownership, or conditional writes from a paired device.
- Triggers embedded inside mission records. A trigger with no mission, such as a chain of actions or a delivery rule, then has no home.

## Consequences

A person who wants triggers in a repository keeps the exported files and applies them. Mission-owned and plugin-owned triggers are the same rows with a different owner.
