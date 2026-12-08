# 0604. The timeline is a projection of the trail, built in the daemon

## Status

proposed

## Context

A session view needs the trail's events turned into something a surface can draw: turns, the steps inside them, answers, switches, and routing decisions. That can happen in the daemon or on each surface. The trail orders events only within a lane, and links lanes by the events that start and end them. Long sessions hold thousands of tool calls.

## Decision

A pure crate in the daemon builds one lane's timeline from the trail's event pages, on demand. The page carries turns as structure: an opener, counted steps that load when a person opens the fold, and a result. A finished turn folds into one row with its duration, step count, model, and fuel. Switches and routing decisions become items at the point where they applied. Subagents are lane items inside the same trail, and only sessions that Vapor itself started are child items with their own trail. Every cursor binds the builder version and the trail's decode epoch, and a cursor from another version gets a reset, never an answer from another position. Links to sessions, lanes, turns, and items open that place in Vapor.

## Alternatives

- Building on each surface sends raw trail events to every surface, including over the relay, and repeats bounding and joining in each.
- Storing built pages creates a second content store and a migration for each builder change.
- A flat list of items with fold rules on each surface loads every step of every turn and copies the rules five times.
- Treating subagents as child sessions contradicts the trail's lanes and needs an order across lanes that the trail does not define.

## Consequences

- A builder change needs no migration.
- A long session opens as its prompts, answers, and one fold row per turn.
- Search inside a session has to run in the daemon, since a surface does not hold folded steps.
