# 0605. Every item carries a fallback

## Status

proposed

## Context

An installed daemon can be newer or older than a surface, and clients add record types without notice. A closed set of item kinds fails a whole page on one new kind, as today's closed view node type does.

## Decision

Item kinds are an open set. Every item carries a fallback label and optional text that a surface draws when it does not know the kind. A trail event that an adapter could not decode becomes an unknown item that names its native type and keeps its raw payload behind a reference. Extension kinds draw from their fallback. Only unknown events written by adapters are counted, by client version.

## Alternatives

- Negotiating a schema version per surface makes the daemon keep old builders.
- Counting every unrecognized event counts events that Vapor wrote, such as fuel stops and outcomes, against a client version.

## Consequences

- The builder writes a useful fallback for every kind, and a test enforces it.
- An older surface shows a new kind as one line instead of failing.
- A client release that adds a record type shows up as a count the day it ships.
