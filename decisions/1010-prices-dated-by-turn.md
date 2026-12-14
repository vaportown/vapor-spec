# 1010. Prices are dated by turn

## Status

proposed

## Context

Fuel prices each model call at the vendor's list price (decision 0103). With one pinned price basis, every change to that basis reprices history: a turn from last month changes its fuel when a price changes today. Catalogs also lag releases and can be wrong.

## Decision

Vapor keeps a price book of dated snapshots in the trail index. Each snapshot comes from models.dev, a public catalog of model prices, and records when it took effect. Vapor ships with the snapshot of its release, so a host that never goes online still prices, and the daemon refreshes once a day. The request carries no session data and no model id.

Each turn is priced by the newest usable snapshot in effect at its start, and every call in the turn uses that snapshot. Prices are the vendor's own API list prices at the standard tier, never a subscription route, which a catalog lists at zero. When no snapshot at the turn's start has the model, the earliest later one that has it is used and the turn is marked late.

Before replacing the last known-good snapshot, `vapor-trail-core` validates every fetched `models.dev` snapshot against deterministic sanity bounds (`fuel.price.quarantine+2`): a snapshot is quarantined and rejected from automatic activation when it introduces a zero or negative vendor rate, a `>= 100x` spike or drop on an existing model's rate, or removes a model used by a recent trail. While quarantined, the last valid snapshot stays active and unknown newly released models are recorded as `unpriced` with a reason rather than guessed (`fuel.price.unpriced`), so a corrupted upstream feed can neither halt sessions for phantom 100x fuel spikes nor make paid turns appear free. A person can inspect and release a quarantined snapshot or add a dated local override.

## Alternatives

- One current basis. Old turns change whenever it moves.
- Fetch prices at every turn. Every call needs the network.

## Consequences

- A fuel figure gains `fuel_book`, a digest of the snapshots it used, and `bases`, the calls priced under each. The mission ledger stores both.
- An old turn keeps its price, and a late price fills a gap without moving anything already priced.
- The daily download is on by default, with a setting to turn it off.
