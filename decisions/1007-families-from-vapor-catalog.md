# 1007. Model families come from Vapor's own catalog

## Status

proposed

## Context

Vapor names a model by its family, not its version, because it always asks for the newest version of a family. Turning a model id into a family needs a catalog. models.dev, a public catalog of models and prices, has a family field, but it files some lines that Vapor's routing must keep apart under one family.

## Decision

Vapor's model catalog decides families. It is one data file that the router (decision 0400) and the trail extractor both read, and it lists each family's vendor, its id patterns with version and date, its aliases, and the effort names each client uses for it.

An id the catalog does not know is looked up in models.dev, whose family and name give the label. An id that neither source knows is shown as the raw id. Vapor never guesses a family.

## Alternatives

- models.dev alone. It merges families that routing needs apart.

## Consequences

- A new family is data in either source and needs no code.
- The router and the trail read the same file, so a family has the same name in routing decisions and in session facts.
- Routing uses a new family only after a person adds it to a model set.
- A test asserts that no catalog id matches two families.
