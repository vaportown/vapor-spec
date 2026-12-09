# 1600. Every session is in a mission

## Status

proposed

## Context

Missions and sessions blend into one list, and missions are meant to supersede sessions, with "session" kept for the conversation inside a mission. Most prompts should stay what a session is today.

## Decision

A prompt, a terminal session, or a rule's start that names no mission creates an ephemeral mission under a built-in definition with one session. It ends when its last session ends or leaves, never restarts its sessions automatically, has no fuel budget, and cannot add an action outside Vapor by its own change without the person. Resuming its session reopens it; no rule, program, or manager does. Its records live as long as its last session's record. A session that leaves a mission joins a new one in the same act. The move to one model is staged and additive: each stage only adds tables and rows, leaves earlier routes and released apps working, and can be turned off, and the backfill has a dry run.

One question stays open. The accepted statement that every mission has a manager predates ephemeral missions. The proposed reading is that a mission which a rule or a schedule wakes on its own has a manager, and one that runs only when the person prompts it has none. The accepted statement keeps its text, with a note, until it is ruled on. The same holds for the accepted statements on the default daily trigger and budgets, on runs decided by the manager, and on fuel only inside missions.

## Alternatives

- A visible mission for every prompt: every quick prompt would gain a name and a frame it does not need.
- Missions only for standing work: two models and two lists, against the goal of one model.

## Consequences

- A quick prompt looks and behaves as a session does today.
