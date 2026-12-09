# 1705. Run twice, replay, and cut over by replay

## Status

proposed

## Context

Stable effect keys and an explainable journal rest on program steps being deterministic.

## Decision

Every production step runs twice, and a step whose two completed runs differ is not committed. Vapor runs only program bytes whose hash matches the pinned definition. Stored steps can be replayed to show which differ and which inputs were not stored, and a program can be checked and run on given inputs without committing or carrying out anything. After an engine change, a mission's program moves to the new engine only when its stored steps replay the same, or the person approves. A mission's own change cannot add a program, change its language, or raise its outside-command rate without the person.

## Alternatives

- Sampling one step in sixteen: a divergence would usually be committed.
- Holding engine upgrades until every stored step is identical: holds security fixes.

## Consequences

- About 0.4 ms extra per step.
