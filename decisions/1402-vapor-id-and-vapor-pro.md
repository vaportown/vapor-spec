# 1402. A Vapor ID for hosted features, and Vapor Pro checked on vapor.town

## Status

accepted

## Context

Vapor runs on one host with no sign-in. The relay, push notifications, and sync run on vapor.town and cost money to serve, so they need a paid plan and an identity to attach it to. The owner and the cross-repository contracts call that identity a "Vapor account". In this spec "account" is a retired name for a harness, so the identity is named Vapor ID and the paid plan Vapor Pro.

On 2026-12-09 the owner chose a 30-day free trial that needs a payment card, one trial per Vapor ID ever, and an annual plan beside the monthly one, with prices kept in Stripe and never written in code. The owner also chose that the iOS app is free on every storefront, requires a Vapor ID, and sells nothing in the app. On the United States storefront it shows a link that opens vapor.town in the browser to subscribe. On every other storefront it shows no price, no purchase wording, and no link to buy.

Device tokens, which a paired device uses to reach vapor.town, never expire today. App Store review requires that an app which creates an identity also lets the person delete it from inside the app.

## Decision

- **No Vapor ID on one host.** Every feature that runs on one host works without signing in. A Vapor ID is needed only for features that run on vapor.town.
- **Vapor Pro gates hosted features.** The relay, push notifications, and sync require Vapor Pro. The active subscription that writing to the web Forum requires is Vapor Pro. vapor.town checks Vapor Pro on every request for them and answers a missing plan with HTTP 402 and an upgrade link. A client never decides entitlement from its own copy of the plan; what it holds changes only what it shows.
- **When Vapor Pro is active.** Vapor Pro is active while the plan is paid or in trial, and for seven days after a renewal payment fails. After those seven days the hosted features stop until payment succeeds.
- **Plans and trial.** Vapor Pro is sold monthly and annually. The first checkout for a Vapor ID that has never had a trial starts a 30-day trial, which needs a payment card. Every price vapor.town shows is read from Stripe's price records.
- **Device tokens expire when idle.** A device token stops working when it is revoked or when it has not been used for 90 days. Each use extends it, and vapor.town records the last use at most once an hour. A client that receives the expired answer treats the token as revoked: it deletes the token and asks the person to pair again.
- **Deleting a Vapor ID.** A person deletes their Vapor ID from the web or from any signed-in app, and confirms by typing its email address. Deletion cancels any Vapor Pro plan at once, revokes every device token, closes the person's relay connections, and deletes the person's records and synced data on vapor.town. When vapor.town holds a key for the analytics service's deletion API, it also asks that service to delete the person profile for the Vapor ID's opaque id. Stripe keeps the billing records that tax and payment law require.
- **The iOS app.** The iOS app is free, offers no in-app purchase, and requires a Vapor ID. It decides what to show from the App Store storefront, not from the device's region or language. On the United States storefront, while vapor.town's update policy leaves the link on, it shows one link that opens vapor.town in the browser to subscribe. On every other storefront, a 402 answer shows that the feature is unavailable on this Vapor ID, without the upgrade link.

## Alternatives

- **Require a Vapor ID for every install.** Local use would depend on vapor.town being up, and a person who never uses hosted features would gain nothing from signing in.
- **Check the plan in each client.** A modified client could unlock hosted features. The server decides because the server serves them.
- **In-app purchase on iOS.** The owner chose not to sell in the app.
- **Device tokens that never expire.** A lost device stays paired until the person remembers to revoke it.
- **Prices in code.** A price change would need a release of every client.

## Consequences

- vapor.town's billing status gains the trial, interval, and grace fields, and the plans read from Stripe.
- Every client handles the 402 answer and the expired device token answer.
- The iOS app reads the storefront before it shows any upgrade text.
- Deleting a Vapor ID cannot be undone, so the confirmation names what is deleted.
