# Free access and the vapor.town account

Vapor is free. You can work on one host without signing in. Sign in to use the relay, push notifications, personal sync, or shared spaces. Your AI provider may charge for its own services. [Decision 1405](../decisions/1405-free-access-and-local-field-boards.md) explains the change.

## Local use and hosted features

spec[identity.local.not-needed]
Every feature that runs on one host MUST work without a vapor.town account.
- was: vapor-id.local.not-needed
- status: accepted
- source: owner 2026-12-09
- applies: core, tui, mac, windows, linux, browser
- evidence: test
- critical: yes

spec[identity.hosted.free]
The relay, push notifications, personal sync, and shared spaces, including creating and hosting a space, MUST work without a paid plan. For each request, vapor.town MUST verify the caller’s identity and permissions independently of billing history.
- status: accepted
- source: owner 2026-12-27
- applies: web, core, mac, windows, linux, ios, android
- evidence: test
- critical: yes

spec[identity.free.no-sales]
Every Vapor feature MUST be free to use. Vapor MUST NOT offer a paid plan, trial, checkout, or purchase link for Vapor on any storefront.
- status: accepted
- source: owner 2026-12-27
- applies: web, core, tui, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

## Device tokens

spec[device-token.idle-expiry]
A device token MUST stop working when it is revoked or when it has not been used for 90 days, and each use MUST extend it, with the last use recorded at most once an hour.
- status: accepted
- source: owner 2026-12-09
- applies: web
- evidence: test
- critical: yes

spec[device-token.expired-as-revoked]
When vapor.town reports that a device token has expired, the client MUST delete the token and ask the person to pair the device again, as it does for a revoked token.
- status: proposed
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test

## Deleting a vapor.town account

The cancellation requirement applies only if the person has a subscription from before the change.

spec[identity.delete.in-app]
A person MUST be able to delete their vapor.town account from inside every app they are signed in to, after confirming with the vapor.town account's email address.
- was: vapor-id.delete.in-app
- status: accepted
- source: owner 2026-12-09
- applies: mac, windows, linux, ios, android, web
- evidence: test, journey

spec[identity.delete.effects]
Deleting a vapor.town account MUST cancel its Vapor Pro plan at once, revoke every device token, close its relay connections, and delete its records and synced data on vapor.town.
- was: vapor-id.delete.effects
- status: proposed
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- applies: web
- evidence: test
- critical: yes

spec[identity.delete.analytics]
When vapor.town holds a key for the analytics service's deletion API, deleting a vapor.town account MUST also ask that service to delete the person profile for the vapor.town account's opaque id.
- was: vapor-id.delete.analytics
- status: proposed
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- applies: web
- evidence: test

## Mobile apps

spec[vapor-pro.ios.free]
The iOS app MUST be free on every storefront and MUST NOT offer an in-app purchase.
- status: accepted
- source: owner 2026-12-09
- applies: ios
- evidence: test

spec[identity.ios.required]
The iOS app MUST require the person to sign in with a vapor.town account.
- was: vapor-id.ios.required
- status: accepted
- source: owner 2026-12-09
- applies: ios
- evidence: test, journey

spec[vapor-pro.android.play-neutral]
The Google Play Android app MUST be free on every storefront, MUST NOT offer an in-app purchase, MUST require signing in with a vapor.town account, and MUST NOT show a price, purchase wording, or an external link to buy on any storefront unless enrolled in an approved Google Play external-link program.
- status: proposed
- source: decisions/2604-android-native-app-and-mobile-qualification.md
- applies: android, web
- evidence: test
- critical: yes

## Retired plan requirements

[Decision 1405](../decisions/1405-free-access-and-local-field-boards.md) replaces the following rules. Their identifiers let a reader trace older releases.

spec[vapor-pro.hosted.required+2]
Creating or hosting a shared space, the relay, push notifications, and personal sync MUST require an active Vapor Pro plan on the caller's vapor.town account, except that an invited member with a free vapor.town account MAY read and post inside a shared space hosted by an active Vapor Pro subscriber. All storage, bandwidth, and push quota for that shared space MUST meter strictly against the hosting subscriber's Vapor Pro plan, and writes to the space MUST freeze if that plan lapses past the 7-day grace period.
- status: retired
- replaced-by: identity.hosted.free
- source: owner 2026-12-13
- applies: web
- evidence: test
- critical: yes

spec[vapor-pro.enforce.server]
vapor.town MUST check Vapor Pro on every request for a hosted feature, and a client's copy of the plan MUST change only what the client shows.
- status: retired
- replaced-by: identity.hosted.free
- source: owner 2026-12-09
- applies: web, core, mac, windows, linux, ios, android
- evidence: test
- critical: yes

spec[vapor-pro.active.grace]
Vapor Pro MUST count as active while the plan is paid or in trial, and for seven days after a renewal payment fails.
- status: retired
- replaced-by: identity.hosted.free
- source: owner 2026-12-09
- applies: web
- evidence: test

spec[vapor-pro.plans.monthly-annual]
Vapor Pro MUST be offered as a monthly plan and as an annual plan.
- status: retired
- replaced-by: identity.free.no-sales
- source: owner 2026-12-09
- applies: web
- evidence: test

spec[vapor-pro.trial.once]
A vapor.town account MUST receive at most one free trial of Vapor Pro, lasting 30 days, and starting it MUST require a payment card.
- status: retired
- replaced-by: identity.free.no-sales
- source: owner 2026-12-09
- applies: web
- evidence: test
- critical: yes

spec[vapor-pro.price.from-billing]
Every price that Vapor shows for Vapor Pro MUST come from the billing provider's price records and never from a number written in code.
- status: retired
- replaced-by: identity.free.no-sales
- source: owner 2026-12-09
- applies: web, mac, windows, linux, ios
- evidence: test

spec[vapor-pro.ios.us-link]
On the United States storefront, the iOS app MUST show one link that opens vapor.town in the browser to subscribe to Vapor Pro, except while vapor.town has the link turned off.
- status: retired
- replaced-by: identity.free.no-sales
- source: owner 2026-12-09
- applies: ios
- evidence: test

spec[vapor-pro.ios.us-link-switch]
The iOS app MUST show the subscribe link only while vapor.town's update policy has the link turned on.
- status: retired
- replaced-by: identity.free.no-sales
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- applies: ios, web
- evidence: test

spec[vapor-pro.ios.other-storefronts]
On every storefront other than the United States, the iOS app MUST NOT show a price, purchase wording, or a link to buy.
- status: retired
- replaced-by: identity.free.no-sales
- source: owner 2026-12-09
- applies: ios
- evidence: test
- critical: yes

spec[vapor-pro.ios.storefront-decides]
The iOS app MUST decide what it shows about buying from the App Store storefront, never from the device's region or language.
- status: retired
- replaced-by: identity.free.no-sales
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- applies: ios
- evidence: test
- critical: yes
