# 1611. A move carries the session's waiting entries

## Status

proposed

## Context

Decision 1610 made a move wait until the old mission had received every earlier event about the session, so that the receiving mission would never show a session that had ended as running. That rule was insufficient. An event the old mission had received but not yet acted on, such as the session's exit, still reached the old mission after the move. Refusing a move for those events as well could keep a busy session from ever moving, because new events about it keep arriving.

## Decision

In the move's transaction, every entry about the session that waits in the old mission's mailbox (including entries in `state = 'held'` while the old mission was waiting for fuel or at its parallel-session limit, coalesced by key and subject to per-rule age expiry under decision 1807) moves to the new mission's mailbox in log order, keeping its key, sequence, and count. The session's stay in the new mission begins at its first event that has not yet been delivered to a mission, so later events go to the new mission. The old mission is told only that the session left. No move is refused because events about the session are outstanding, so a move applies at once. This is the same hand-over a mission's ending makes to the root supervisor.

## Alternatives

- Refusing a move until the old mission has received the earlier events (decision 1610): an exit received but not yet acted on still reaches the old mission.
- Refusing a move until the old mission has also acted on them: a busy session might never move.
- Letting the old mission act on its waiting entries after the move: it would act on a session it no longer holds.

## Consequences

- `mission.move.busy` is retired and replaced by `mission.move.carries-entries`, and `mission.move.events-in-order` gains a version that states this rule.
- The person no longer sees "try again in a moment" for a move, and a rule, a program, or an approved request from an agent is never told a move failed for this reason.
- The formal model of moves gains the same step.
