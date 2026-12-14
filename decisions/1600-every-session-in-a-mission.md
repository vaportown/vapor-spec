# 1600. Every session is in a mission

## Status

proposed

## Context

Missions and sessions blend into one list, and missions are meant to supersede sessions, with "session" kept for the conversation inside a mission. Most prompts should stay what a session is today.

## Decision

A prompt, a terminal session, or a rule's start that names no mission creates an ephemeral mission under a built-in definition with one session. It ends when its last session ends or leaves (and, since decision 1610, no entry about its sessions waits), never restarts its sessions automatically, has no fuel budget (including exemption from global and project fuel budgets unless opted into a governed mission definition; decision 1608), and cannot add an action outside Vapor by its own change without the person. Resuming its session reopens it; no rule, program, or manager does. Its records live as long as its last session's record. A session that leaves a mission joins a new one in the same act. While a mission is waiting for fuel or at its parallel-session limit, matching rule firings enter its mailbox in the `held` state (coalescing by key with per-rule age expiry; decision 1807) rather than being dropped at trigger match time.

The move to one model is staged and additive: each stage only adds tables and rows, leaves earlier routes and released apps working (`mission.compat.earlier-apps`), keeps every earlier mission command and option working under its earlier name (`mission.compat.verbs-kept`), leaves earlier stored rows paused so a downgraded daemon runs nothing from out-of-date fuel figures (`mission.upgrade.downgrade-safe`), can be turned off, and has a dry run for backfill. Mission state, journal, and fuel are offered as named queries and mission commands as named actions for Field views (`mission.data.named`), and any reference to a mission leaving its host names that host (`mission.reference.host-qualified`).

An ephemeral mission under the built-in ephemeral definition, which holds no rules and no program, has no manager while it has no rules or program of its own; decision 1608 governs default manager mode across mission kinds, default daily triggers and budgets, and fuel exemptions.

## Alternatives

- A visible mission for every prompt: every quick prompt would gain a name and a frame it does not need.
- Missions only for standing work: two models and two lists, against the goal of one model.
- Mutating earlier mission tables in place: breaks released apps and risks running stale balances after a downgrade.

## Consequences

- A quick prompt looks and behaves as a session does today.
- Decision 0309 is superseded by this record.
