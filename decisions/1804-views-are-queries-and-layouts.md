# 1804. Views are queries and layouts

## Status

proposed

## Context

Views must hold no code, and every record should be inspectable without anyone writing a view.

## Decision

A view is a named query from the registry, its arguments as literals or parameters the host binds, a catalog layout, and optional actions, contributed by a definition or a data package. Every record kind has an inspector view generated from its declared shape, and definitions and packages contribute more small views per kind for the person to choose among. The terminal interface shows the same rows as a table or the inspector when it cannot draw a layout. A mission's own views change under its evolve setting; the person's regions change through proposals.

## Alternatives

- Definitions declaring queries: puts query text in a definition.

## Consequences

- Each surface draws what it can, and says when it falls back.
