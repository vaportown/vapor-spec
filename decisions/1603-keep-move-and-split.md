# 1603. Keep, move, and split

## Status

proposed

## Context

A person needs to add a session to a mission and to turn a session into a mission. A running harness cannot change model mid-turn, and a move must not leave rules or grants ambiguous.

## Decision

Keep turns a session's ephemeral mission into a kept mission in place: no copy, no new session. Move makes a session the child of another mission on the same host without restarting, interrupting, or typing into its harness, except one note at its next turn boundary when the target's definition asks for one. After a move, rules apply from the next event, grants from the next request, routing from the next launch decision, and fuel budgets to fuel spent after the move. In the same act the old mission's planned effects on the session fail, its fuel reservation settles, and its open Decisions about the session (except uncertain outcomes) are withdrawn and asked again in the new mission; the session's entries still waiting in the old mission move with it, and the old mission is told only that it left (decision 1611). Every interface previews what a move changes. A keep, move, or split asked from inside a session is a Decision for the person.

## Alternatives

- Restart the session under the new mission: loses the turn and surprises the person.
- Apply everything at the next turn boundary: a session working for an hour would run under the old grants all that time.
- Let agents move sessions within their grants: an agent could move itself into a mission with wider grants.
- Moves across hosts: a mission's journal and mailbox would need agreement across hosts.

## Consequences

- A domain used from two computers is two missions, or one mission moved between them by the person.
