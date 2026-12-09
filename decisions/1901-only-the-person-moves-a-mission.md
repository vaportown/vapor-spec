# 1901. Only the person moves a mission

## Status

proposed

## Context

The owner wants a mission to move to another computer and never to run twice by accident.

## Decision

In this version a mission moves between hosts only by the person's own act: a move now, a request to move when the claim holder is next online, or a forced move made at that moment. A mission's own agent may add or narrow requirements, but removing or widening one, changing its author, or changing a home setting is a Decision for the person, home settings are the person's alone, and no self-change moves a mission by itself. When the mission's host cannot run it, one Decision names each unmet requirement, what would meet it, and the hosts that can.

## Alternatives

- Automatic forced takeover after a silence: a laptop that is merely asleep would lose its missions, inviting the duplicate the owner wants prevented.
- A forced move scheduled in advance: needs more ordering rules on the relay; deferred.

## Consequences

- A mission on a dead host waits for the person, and one act on any device moves it.
