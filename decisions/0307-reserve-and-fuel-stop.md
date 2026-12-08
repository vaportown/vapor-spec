# 0307. A session stops at its reserve, checked between model requests

## Status

proposed

## Context

The owner writes that a session in a mission stops "if a turn crosses the fuel budget". A turn can be one model request or hours of them, and under ultra mode one turn can run many workers at once. Before this change a mission's fuel was priced only after the session exited.

## Decision

A session start in a mission with a fuel budget reserves what the covering budgets have left, less a set-aside for the manager's next turn, and that reserve is the most the session may spend. Sessions that run at the same time cannot spend the same fuel. Vapor stops the session at its reserve, which comes at or before the budget's crossing, in three layers: before the next model request where the client allows a hook, at the end of the turn everywhere, and by interrupt at a ceiling above the reserve. Under ultra mode Vapor interrupts the turn when the projected spend of the session and its workers reaches the reserve. A stopping budget admits a session only on a harness whose fuel Vapor can measure while it runs. A budget converted from the earlier continuous allowance may let a session finish past its limit, as before, until its owner changes it.

## Alternatives

- Stop only at the end of the turn. One long turn can spend several times a daily budget.
- Terminate the process at the line. The turn's record is lost and its fuel cannot be priced from the client's files.
- Keep the earlier debt rule for every mission. It never stops, which contradicts the owner's sentence.
- Use each client's own spend limit. Only one provider offers one.
- Project and interrupt every session as under ultra mode. An ordinary session has one request in flight, so the projection gains little and cuts off turns that would have finished slightly past the line.

## Consequences

How close a stop lands to the line depends on the provider, so every stop records its overshoot and the next refill repays it. Antigravity harnesses cannot serve a stopping budget until their launches are metered. The request hook inside subagents needs a live check per provider.
