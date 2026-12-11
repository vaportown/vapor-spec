# 1906. Available operations on a host

## Status

proposed

## Context

A person can connect a browser profile on one computer and ask an agent on another computer where a job can run. The first computer may sign out or withdraw access while the second computer is offline. A user-authored extension may also describe a local operation that it offers.

## Decision

Represent an available host operation as a kind of placement fact. A host owns its published rows. An extension contributes only its own kinds, within the scope that the person authorized. Each revision names its origin, kind, opaque resource, operation, audience, observed time and expiry. The kind describes permitted evidence, fields, sizes and maximum age. A revision with an unsupported schema gives an unknown result. A person can inspect the origin and freshness in Settings.

The candidate host resolves the request against a fresh local fact for the same resource. It checks the caller's current grant at use time. A browser profile can be linked to a service through a person-directed account flow. A status probe consumes a scoped local outcome from that flow. A network check belongs to the integration's authorized operation. A background placement probe never opens a private site or enumerates browser history. Evidence of the person's chosen identity remains distinct from evidence that an operation succeeded.

A sealed projection for another device includes only the fields permitted for that reader. Advance the host revision on changes, including revocation. A replica remembers the highest authenticated revision for the same host, issuer, kind, resource, operation and audience across restart. Contradictory content at the same revision makes the offer unknown until a newer authenticated revision resolves it. A disconnected reader can show when it last saw an offer. A queued older positive result cannot reintroduce an offer after the later revocation. An expired or stale offer requires rechecking on the host.

Field can preserve a cited observation about past availability when the person chooses to save one. Trail can retain the reason for a placement or refusal. Neither historical record confers current authority.

## Alternatives

The existing Field history can answer what was observed at a past time. It would require an additional live resolution step for the job. Publishing a registry of credentials would disclose information unnecessary for placement.

## Consequences

A project can add a capability kind without shipping a new browser inventory. Review a kind's disclosure and grant scope before it is made discoverable on another computer. A missing sensor, expired offer, unsupported version and missing permission each need an explicit result in the local diagnostic. Unauthorized readers receive the same result as for an undiscoverable resource.
