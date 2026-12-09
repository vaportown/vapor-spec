# 1506. Definitions are data, pinned by hash

## Status

proposed

## Context

A mission's behaviour must be readable, checkable, diffable, syncable, and stable while it runs. The owner approved "behaviour is data first" and running work pinned to its definition.

## Decision

A definition is one JSON document, hashed over its canonical bytes and stored by hash; TOML is accepted as input only. A running mission runs every step under the version it is pinned to and moves only by an explicit move or an applied self-change, between steps. Saving checks the document without running any rule, program, or model, other than a program's own fixtures in a confined worker, and refuses it with every problem located. Only the mission's own definition is pinned; project and global settings are read at their heads, and each step records which it read. A mission with no definition of its own runs one conversation and finishes when it ends. The host's global definition holds host-wide settings, project sections, and standalone rules, and only the person writes it.

## Alternatives

- TOML as the stored form: no canonical form, so two equal documents could hash differently.
- Pinning every scope: a change to global routing would need a move of every mission.

## Consequences

- A mission that needs a value fixed sets it in its own definition.
