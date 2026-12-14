# Updates

A Vapor program learns about a new release from vapor.town, installs it only from a signed release manifest, and never restarts the daemon while a session is live. Decision 1401 explains each choice.

## The update check

spec[update.check.vapor-town]
A Vapor program MUST ask vapor.town for the newest release on its release channel, and MUST read the latest release manifest from GitHub only when vapor.town does not answer.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[update.check.anonymous]
An update check MUST carry only the product, version, release channel, operating system, architecture, and install method, and MUST NOT carry an install id, a vapor.town account's opaque id, or a cookie.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, web
- evidence: test
- critical: yes

spec[update.policy.reviewed]
vapor.town MUST take a release's rollout percentage, blocked versions, minimum supported version, and critical flag only from a policy file that changes through a reviewed change to its repository.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: web
- evidence: test

spec[update.check.opt-out]
While updates are turned off, a Vapor program MUST NOT check for or install updates, and while automatic updates are off or it runs in continuous integration, it MUST NOT check in the background.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

## The release manifest

spec[release-manifest.signed]
A Vapor program MUST NOT install a release unless its release manifest carries a valid signature from a key in the program's key ring.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes

spec[release-manifest.absent]
When a release has no signed release manifest, self-update MUST install nothing and MUST tell the person that no signed manifest exists.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[release-manifest.digest]
A Vapor program MUST NOT install an artifact whose digest differs from the one the release manifest lists for it.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[key-ring.any-key+2]
A Vapor program's key ring MUST group public keys by algorithm family as `required` or staged `optional`, require at least one valid signature from every `required` family on a release manifest, and ignore unrecognized `<alg>:` signature lines up to a fixed line cap while rejecting signature files past that cap.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[key-ring.rotation+2]
A new signing key MUST ship in the key ring of a release before any release manifest is signed with it, a key MUST stay in the key ring until every supported release carries its successor, and a staged `optional` post-quantum algorithm family MUST NOT be promoted to `required` until every non-EOL rollback target manifest has been retroactively co-signed with that family.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

## Installing a release

spec[update.install.newer-only]
A Vapor program MUST NOT install a version that is not newer than the installed one, except when it rolls back from a blocked version.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

spec[update.install.blocked]
A Vapor program MUST NOT install a blocked version, and while it runs one it MUST roll back to the newest older version kept on the host.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[update.install.atomic]
A Vapor program MUST switch to a new version in one atomic step, so an interrupted update leaves the installed version runnable.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[update.install.rollout]
A Vapor program MUST take a release only when its rollout bucket is below the release's rollout percentage or the release is critical, and MUST derive the bucket from a local rollout seed that never leaves the host and is not the telemetry salt.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

spec[update.install.package-manager]
A Vapor program installed by a package manager MUST NOT replace its own files, and MUST instead tell the person that a release is available and how their package manager updates it.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes

## The apps

spec[update.apps.own-channel]
The Mac app and Vapor Browser MUST update only from a signed Sparkle appcast and MUST NOT replace their own files when a package manager installed them. The iOS app MUST update only through the App Store, and MUST ask the person to update when it is older than the minimum supported version that vapor.town reports.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: mac, browser, ios
- evidence: test

## Restarting the daemon

spec[update.daemon.idle-restart]
An update MUST NOT restart the daemon while any session is live, and MUST NOT end a session to restart it.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- critical: yes

spec[update.daemon.restart-when-idle]
The daemon MUST restart into a pending update only after 60 seconds with no live session, or when the person asks it to restart.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[update.daemon.quiesce-effects]
Before restarting into an update or on a person-requested restart, the daemon MUST enter a draining mode that refuses new mission steps, persists in-flight unconfirmed effects as `unknown` so recovery cannot repeat non-idempotent side effects, and releases or hands over its listening sockets and store locks cleanly before the new process binds them.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test, model
- critical: yes

## The feature list

The daemon already publishes its feature list under the second route version, which is the list that `naming.compat.features` requires. Decision 1401 adds the update fields to that same route, and `naming.compat.no-feature-list` covers a daemon that predates it.

spec[update.daemon.pending-shown]
The daemon MUST publish any pending update and its count of live sessions beside its feature list.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

spec[update.install.locked-binary]
On an operating system that forbids overwriting a running executable, a direct self-update MUST verify the signed release manifest and artifact digest, refuse directory junctions and reparse points, unpack into a versioned directory, and switch via an immutable launcher pointer rather than overwriting a mapped binary in place.
- status: proposed
- source: decisions/2600-windows-desktop-app-and-packaging.md
- applies: core, windows
- evidence: test
- critical: yes

spec[update.apps.desktop-channels]
A desktop app installed directly MUST update only from a signed release manifest or signed platform appcast, and a desktop app installed by a package manager or store MUST NOT replace its own files.
- status: proposed
- source: decisions/2600-windows-desktop-app-and-packaging.md
- applies: core, ui, mac, windows, linux
- evidence: test
- critical: yes
