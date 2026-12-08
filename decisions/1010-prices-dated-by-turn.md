# 1010. Prices are dated by turn

## Status

proposed

## Context

Fuel prices each model call at the vendor's list price (decision 0103). With one pinned price basis, every change to that basis reprices history: a turn from last month changes its fuel when a price changes today. Catalogs also lag releases and can be wrong.

## Decision

Vapor keeps a price book of dated snapshots in the trail index. Each snapshot comes from models.dev, a public catalog of model prices, and records when it took effect. Vapor ships with the snapshot of its release, so a host that never goes online still prices, and the daemon refreshes once a day. The request carries no session data and no model id.

Each turn is priced by the newest usable snapshot in effect at its start, and every call in the turn uses that snapshot. Prices are the vendor's own API list prices at the standard tier, never a subscription route, which a catalog lists at zero. When no snapshot at the turn's start has the model, the earliest later one that has it is used and the turn is marked late.

A fetched snapshot is quarantined, not used, when it drops a vendor price to zero, changes a price more than five times, or removes a model a recent trail used. A person can release it or add an override that takes effect from its own date.

## Alternatives

- One current basis. Old turns change whenever it moves.
- Fetch prices at every turn. Every call needs the network.

## Consequences

- A fuel figure gains `fuel_book`, a digest of the snapshots it used, and `bases`, the calls priced under each. The mission ledger stores both.
- An old turn keeps its price, and a late price fills a gap without moving anything already priced.
- The daily download is on by default, with a setting to turn it off.
