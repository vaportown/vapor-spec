# 0309. New mission formats sit beside the earlier ones

## Status

superseded by 1600

## Context

Released Mac and iOS apps decode mission JSON with closed lists of wake kinds and actions, and the earlier request types reject unknown fields. An installed daemon can be older than the CLI. Missions already run on people's machines with live fuel balances, and other parts of Vapor, such as Forum and Fields, need to name missions and runs across machines.

## Decision

New tables and new routes under the second route version sit beside the frozen earlier ones. Each existing mission converts once, when nothing is in flight, into a definition that reproduces its behaviour, and it keeps that behaviour until its owner changes it. The earlier routes keep serving projections, every earlier command and option keeps working under its earlier name, and the stored earlier record is left paused, so a downgraded daemon runs nothing from out-of-date fuel figures. Mission data is offered as named queries and actions that a Field can bind to. A reference to a mission or a run that leaves its machine names that machine.

## Alternatives

- Add fields to the earlier types. Every released app and every older daemon rejects them.
- Convert in place. There is no way back, and a downgrade would run from old balances.
- Run both mission machines for good. Two schedulers to keep correct.
- Write duplicate earlier rows for every new mission. Two copies of each record to keep consistent, and a downgraded daemon would see runnable rows.

## Consequences

For a time the store holds both formats. The relay and the cloud must learn the new routes before paired devices use them. Converted missions are a stated exception to the owner's manager and fuel-stop statements until their owner converts each one. The earlier code path can be removed once no stored mission needs it and no supported app reads it.
