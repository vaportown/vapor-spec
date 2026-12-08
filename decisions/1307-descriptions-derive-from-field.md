# 1307. Every description of Vapor starts from FIELD.md

## Status

proposed

## Context

The owner wants the belief behind Vapor in every place Vapor describes itself: the organisation profile, the site, and each repository's opening. Those descriptions must also claim only what the products do.

## Decision

`FIELD.md` at the root of this repository states the belief. Every description starts from it and claims only what ships, and each change to one is checked sentence by sentence in review.

## Alternatives

- Put the whole belief in every product's opening. It would claim more than products such as Vapor Browser do, and it would not fit a short repository lead.

## Consequences

- The profile and the site's home page carry the belief and the word Field. Product leads describe what each product does and use the word Field only where the product holds part of one.
