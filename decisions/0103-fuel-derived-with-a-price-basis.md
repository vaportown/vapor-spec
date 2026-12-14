# 0103. Fuel is derived from usage counts and a named price basis

## Status

proposed

## Context

Fuel is one US cent of usage at the standard list price of the model that did the work. Today it is computed on read and stored as a bare integer in the mission ledger, with no record of the prices it used. Clients disagree on whether input counts include cache reads, and some report one call several times. Mission budgets need a figure while a session runs, and a figure that a session could supply would let the session being limited write its own limit.

## Decision

Vapor stores usage per model call in disjoint classes (fresh input, cache read, cache write, and output) and counts each call once. Fuel is computed from those counts and a price basis: a named, pinned table of list prices. Every figure, shown or stored, carries its basis, its count of priced and unpriced calls, and a reason for each unpriced call. A figure never guesses a price.

The daemon reads each live session's own files as they grow, pricing usage in-process through the linked pure-Rust `vapor-trail-core` crate without spawning a subprocess per event or tick (decision 0109), and keeps a running figure that includes every model call written so far and every lane. No route accepts a fuel reading from a wrapper, a hook, a session, or a plugin. The same data answers fuel by turn, lane, segment, and model. When a session has ended and every lane is complete, the trail settles with a final figure or states why it cannot.

## Alternatives

- Store fuel on each usage record. A price change then rewrites history or splits it.
- Trust a client's own cost readout. Only one client has one, and it is the client's estimate.
- Read usage from a client's live protocol. Finer than the files, and no session runs that way today.
- Accept a running reading from the wrapper. Faster to build, and the limited process would report its own spend.

## Consequences

The running figure lags by at most one model call. A surface can show the priced share beside the number. Anything that stores a settled figure outside the trail, the mission ledger first, stores the basis with it.
