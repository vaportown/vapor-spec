# 1705. Run twice, replay, and cut over by replay

## Status

proposed

## Context

Stable effect keys and an explainable journal rest on program steps being deterministic.

## Decision

Every production step runs twice, and a step whose two completed runs differ is not committed. Vapor runs only program bytes whose hash matches the pinned definition. Stored steps can be replayed to show which differ and which inputs were not stored, and a program can be checked and run on given inputs without committing or carrying out anything. Journal compaction retains at least the last `N` committed program steps alongside the latest mission snapshot (`journal.retention+2`), and after an engine change (including QuickJS-NG upgrades mapping persisted legacy `js2/*` language ids), a mission's program cuts over cleanly when its retained stored steps replay with the same results, when the mission has `0` prior executed program steps, or when the person approves (`program.engine.cut-over+2`). A mission's own change cannot add a program, change its language, or raise its outside-command rate without the person.

## Alternatives

- Sampling one step in sixteen: a divergence would usually be committed.
- Holding engine upgrades until every stored step is identical: holds security fixes.

## Consequences

- About 0.4 ms extra per step.
