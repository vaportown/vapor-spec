# 0806. Provider means the product, vendor means the company

## Status

proposed

## Context

The owner groups harnesses by provider: Claude, Codex, and Antigravity. Vapor Trail, the receipt files between Vapor and Vapor Trail, and the site's documents have used "harness" for the provider and "provider" for the company whose models it serves. Vapor Trail's index holds data no native file can rebuild, and an older Vapor Trail refuses a newer schema.

## Decision

Provider means one of the supported products, and vendor means the company, in every component. Inside Vapor Trail the words move in the order the trail design sets: a vendor flag and column first, and the provider flag changes meaning one release later. New names appear only in new export versions and new views, and the existing public views stay frozen. A key that crosses between Vapor and Vapor Trail is read under both names while it moves, and a message whose two keys disagree is refused.

## Alternatives

- **Rename Vapor Trail's tables in place.** A migration of data no native file can rebuild, in code that is being replaced.
- **Call the provider column "client".** Client is the agent program a harness runs, which is a different concept.

## Consequences

- These statements replace the earlier trail-only vendor statement.
- "Provider" changes meaning inside Vapor Trail in one release, and that release's notes say so.
