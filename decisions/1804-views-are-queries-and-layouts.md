# 1804. Views are queries and layouts

## Status

proposed

## Context

Views must hold no code, and every record should be inspectable without anyone writing a view.

## Decision

Every region, record inspector, Field view, and app interface is one `ViewDescription` (`ui.view.document+3`): a flat map of catalog components, zero or more named query bindings from the registry with arguments as literals or parameters the host binds (including an installation's chosen collection under `app.install.binding`), a catalog layout per size class, and optional named actions, contributed by a person, a definition, or a data package. Every record kind has an inspector `ViewDescription` generated from its declared shape (`view.inspector.every-kind`), and definitions and data packages contribute further views per kind for the person to choose among. The terminal interface shows the same rows as a table or the inspector when it cannot draw a layout. A mission's own views change under its evolve setting; the person's regions change through `0502` typed-operation proposals.

## Alternatives

- Definitions declaring queries: puts query text in a definition.

## Consequences

- Each surface draws what it can, and says when it falls back.
