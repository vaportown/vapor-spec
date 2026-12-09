# 1507. Self-change within what a mission holds

## Status

proposed

## Context

The owner chose self-evolving missions as the default, with a setting to ask the person before each change. A change that runs later runs with the person's authority, so it must not widen what the mission may do.

## Decision

A mission's own agents may change its definition under its evolve setting, effective from its next entry. Vapor checks each change against the grants and resolved settings the mission holds when it is checked and again when a waiting change is applied. A change that widens grants or spend-bearing settings, changes the evolve setting, reaches another mission, a project, or the global definition, changes the program's language, or touches a rule or setting the person wrote and did not mark open, is a Decision for the person. A rule an agent adds that acts outside Vapor carries a rate and an end condition within a maximum the kernel sets. Self-changes are rate-limited and held for a day when a mission keeps changing back and forth. Every version records its author, session, reason, and diff, and the person can undo a self-change with one command that keeps their later edits.

## Alternatives

- Agents propose and the person approves every change: the owner chose self-evolution as the default.
- Checking against the definition the change was based on: a stale base could widen what the mission now holds.

## Consequences

- Missions that are not kept get two more bounds: no automatic restarts, and no new outside effect from a self-change without the person.
