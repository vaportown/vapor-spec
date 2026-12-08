# 0703. Forum is read through named queries

## Status

proposed

## Context

View descriptions must not contain code or SQL. Three presentations of the same records need different reads, and Fields bind widgets to queries with live subscriptions.

## Decision

Forum declares six named queries as data, and the core's record engine runs them. The general query over posts takes equality filters, a fixed set of orders, and a grouping, with no expression language, and a saved filter is a set of arguments. The queries sit in the shared query registry, are read through the shared query routes, and can each be subscribed to: the engine derives change keys from each applied operation, so only affected subscriptions re-run, and a change that arrives through sync updates subscribers the same way. Each query declares the data class that serves people's written content only to the person's own signed-in clients, and a relayed result leaves out records in local spaces.

## Alternatives

One query per presentation: every new experience would need a daemon release. Saved read-only SQL: ties every Field to the table layout. A query function in plugin code: it cannot run on the phone, where no plugin code runs.

## Consequences

A filter the query cannot express needs a new argument or order in the engine, added once for every plugin. Forum adds no query route of its own.
