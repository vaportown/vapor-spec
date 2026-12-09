# 1509. One registry that describes everything

## Status

proposed

## Context

The owner approved that everything has an address and can describe itself to a person or an agent.

## Decision

One registry lists and explains every command, event kind, record kind, setting, grant family, Decision kind, rule, view, and mission, each with a summary, a schema where one applies, its source, and the grants it needs. For a mission it also says why it last did what it did, from its journal.

## Alternatives

- Documentation kept apart from the product: it drifts from what the daemon accepts.

## Consequences

- Agents learn the vocabulary from the product itself.
