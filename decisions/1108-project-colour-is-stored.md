# 1108. A project's colour is a stored assignment

## Status

proposed

## Context

Project chips on cells, rows, and panel headers need distinct colours. The first projects should get the most distinct colours, and a project's colour must stay the same across restarts and on all the person's devices. A project's identity comes from decision 1004.

## Decision

Vapor uses an eight-slot palette, measured for normal vision and for common colour-vision deficiencies and ordered so the most distinct colours come first. Each project gets a stored record of its slot, synced to the person's other devices:

- Projects receive slots in order of their earliest sighting on any host. Each takes the lowest slot no recently active project holds.
- Once assigned, a slot never changes by itself, even when a later sync reveals an earlier sighting of another project.
- When two hosts assign one slot to two projects before they sync, every device computes the same repair, and the later project moves.
- The person can choose another colour for a project. The choice is per project, never per session.

The chip always writes the project's name in ink. Colour is a small swatch beside it.

## Alternatives

- Hash the project id to a slot. It needs no record, but with only two projects in view they share a colour one time in eight, and the first colours are not the most distinct.
- Recompute slots on every device from sighting order. Colours would change when a late sync reveals an earlier sighting.

## Consequences

- With more than eight active projects, colours repeat and the names carry identity.
- The palette is a group of interface tokens, checked in continuous integration.
