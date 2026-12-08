# 1302. A Field is read from the stores that keep each kind

## Status

proposed

## Context

Browsing everything in a Field could mean copying everything into one table. Each kind already has a store with its own sync, privacy, and retention rules.

## Decision

Browsing a Field asks the list query of each store with the same filters and merges the rows by time. Search stays the derived index of decision 1200. Nothing is copied into a store for the Field.

## Alternatives

- A Field table fed by events. It would be a second copy with its own sync, retention, and deletion bugs.

## Consequences

- One browse costs a merge over at most one page of rows from each store.
- Each store keeps its own privacy rules.
- A store that is disabled, such as Forum when its plugin is off, drops out of the result, and the result says which kinds it left out.
