# 1405. Make Vapor free and keep Field project boards local

## Status

accepted

## Context

[Decision 1402](1402-hosted-identity-and-vapor-pro.md) tied the use of paired devices and shared spaces to a paid plan. Hosted Field offered a place to upload copies of project decisions and notes. On 2026-12-27 the owner chose to retire Hosted Field and make Vapor free.

## Decision

Keep Field project boards on the computer where people and agents work. Stop accepting uploads and edits to copies on vapor.town. Other records, including personal sync and Field views, keep their own storage rules.

Remove the payment requirement from every Vapor feature. A person can create a shared space, accept ownership of one, or use a paired phone without a trial or payment card. A failed payment cannot freeze a space or disconnect a device. End plan offers on the website and in every app.

Keep the sign-in, device token, and deletion rules from decision 1402. Each service checks the caller’s permissions. Invitations, membership, device revocation, and usage limits continue to apply.

## Alternatives

Offering Hosted Field for free would continue to collect copies of project records. Closing checkout alone would leave relay access behind a paid plan.

## Consequences

Removing the offer does not cancel prior subscriptions or erase uploaded records. People who subscribed need a way to manage those subscriptions. People who uploaded boards need a way to download or delete their copies.

AI providers set their own prices. This decision leaves the source license unchanged.
