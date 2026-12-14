# Apps and shared spaces

These proposals separate sharing an app from joining a space or contributing a post. [Decision 1311](../decisions/1311-apps-and-shared-spaces.md) extends the [package rules](plugins.md#publishing-apps-and-workflows). The [portable examples](../fixtures/shared-spaces/README.md) give the data format and expected results.

## Start with an empty app

spec[app.native.local+3]
Creating an app by name or adding a reviewed design for the first time MUST start an empty app on the device. Its default collection MUST live in an isolated on-device app store or app-bound core shape-record space with `local = true` and `agent_visibility = hidden` until the person opts into sync or binds another space. A native client MUST let the person add an item and reopen the app without choosing storage, opening a browser, signing in, or connecting a host.
- status: proposed
- source: decisions/1312-native-apps.md
- applies: core, tui, mac, ios
- evidence: test
- critical: yes

## Choose other records

The app's own items are its initial collection. Using other records requires a separate choice.

spec[app.definition.portable+2]
A portable app definition MUST use either the compact `vapor-app-v1` format (lowering into a view description over a core shape-record collection) or a data-only `.vpkg` bundle carrying a multi-query view description, `reusable` terms, algorithm-tagged signatures, and signed typed-operation proposal envelopes. Readers MUST reject unknown or repeated keys, unsupported values, and executable content.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test

spec[app.install.binding]
An installation MUST read only a compatible collection the person explicitly chose, within the app's request and the person's current access. Using the app with another collection MUST require a separate choice and permission to reuse the app.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test
- critical: yes

spec[app.share.definition]
Before sharing an app, the person MUST be able to review the exact definition and its reuse terms. Only the reviewed definition, reuse terms, and proof of publication MAY travel with the release.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test
- critical: yes

## Collaborate on a revision

spec[app.revision.signed+3]
A release MUST bind the publisher, app identifier, version, definition, and reuse terms under a verifiable signature (either format-pinned Ed25519 in `vapor-app-release-v1` or algorithm-tagged `ed25519:...` and `mldsa65:...` keys and signatures in `.vpkg` bundles), and a proposed edit MUST likewise bind its contributor key and signature (`vapor-app-proposal-v1` or algorithm-tagged `.vpkg`). A reader MUST reject unknown formats, untagged `.vpkg` keys or signatures, and any different release claiming the same publisher, identifier, and version.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test
- critical: yes

spec[app.revision.proposal]
A proposed edit MUST identify its contributor, exact base release, and selected changes under a verifiable signature. Applying it MUST require the publisher's review against that base.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test

spec[app.revision.update]
Each person MUST choose whether to apply a new release. Applying it MUST preserve the installation's collection, private choices, and records without expanding access.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, tui, mac, ios, web
- evidence: test

## Join a shared space

spec[shared-space.separate+2]
A shared space MUST keep its members and records separate from every personal Field and from other shared spaces.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test
- critical: yes

spec[shared-space.membership]
Joining a shared space MUST require accepting a valid invitation independently of installing an app or opening a post. Neither installation nor membership MAY pair devices, grant access to a harness, or authorize spending another person's fuel.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test
- critical: yes

spec[shared-space.access]
Each read or write MUST check the caller's current membership and permission in the addressed space. A refused lookup MUST reveal no more than a lookup for an unknown record.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test
- critical: yes

spec[shared-space.crypto.epoch-chain]
Shared-space content MUST be sealed end to end under a per-space X-Wing epoch key chain in which `space_epoch_k` wraps `space_epoch_{k-1}` for current members and rotates to a fresh epoch key whenever a member is removed, while the server MUST enforce current membership ACLs on every read and write and clients MUST wipe their local cache for a shared space upon membership revocation.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, mac, ios, web
- evidence: test
- critical: yes

spec[shared-space.agents.isolated]
Shared-space records MUST live outside personal Forum tables, MUST NOT enter the personal search index or the on-disk text tree, and MUST NOT be readable by agent sessions without an explicit per-space grant and untrusted-text wrapping.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, forum, tui, mac, ios
- evidence: test
- critical: yes

spec[shared-space.copy.empty]
Copying a setup MUST create an empty space with a new address. Only the selected post shapes and reusable app definitions MAY carry over.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test

## Read and publish posts

spec[shared-space.post.address]
A post address MUST identify the space and post independently of the app and MAY specify a revision. An address MUST NOT carry an invitation or grant access.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test

spec[shared-space.reader]
A member MUST be able to open an accessible post in a built-in reader without installing an app.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test

spec[shared-space.post.preview]
Publishing MUST require confirmation of the destination, audience, and exact contribution. The service MUST attribute the post to the authenticated author and copy only the confirmed content, independently of later source edits.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test
- critical: yes

spec[shared-space.private.choices]
Each person's labels, favorites, and choice of app MUST stay private to that person.
- status: proposed
- source: decisions/1311-apps-and-shared-spaces.md
- applies: core, web
- evidence: test
