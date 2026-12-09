# Updates

A Vapor program learns about a new release from vapor.town, installs it only from a signed release manifest, and never restarts the daemon while a session is live. Decision 1401 explains each choice.

## The update check

spec[update.check.vapor-town]
A Vapor program MUST ask vapor.town for the newest release on its release channel, and MUST read the latest release manifest from GitHub only when vapor.town does not answer.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, ios, browser, web
- evidence: test

spec[update.check.anonymous]
An update check MUST carry only the product, version, release channel, operating system, architecture, and install method, and MUST NOT carry an install id, a Vapor ID, or a cookie.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, ios, browser, web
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
- applies: core, mac, browser
- evidence: test

## The release manifest

spec[release-manifest.signed]
A Vapor program MUST NOT install a release unless its release manifest carries a valid signature from a key in the program's key ring.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

spec[release-manifest.absent]
When a release has no signed release manifest, self-update MUST install nothing and MUST tell the person that no signed manifest exists.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

spec[release-manifest.digest]
A Vapor program MUST NOT install an artifact whose digest differs from the one the release manifest lists for it.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

spec[key-ring.any-key]
A Vapor program MUST accept a release manifest signed by any one key in its key ring.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test

spec[key-ring.rotation]
A new signing key MUST ship in the key ring of a release before any release manifest is signed with it, and a key MUST stay in the key ring until every supported release carries its successor.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

## Installing a release

spec[update.install.newer-only]
A Vapor program MUST NOT install a version that is not newer than the installed one, except when it rolls back from a blocked version.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test

spec[update.install.blocked]
A Vapor program MUST NOT install a blocked version, and while it runs one it MUST roll back to the newest older version kept on the host.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

spec[update.install.atomic]
A Vapor program MUST switch to a new version in one atomic step, so an interrupted update leaves the installed version runnable.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

spec[update.install.rollout]
A Vapor program MUST take a release only when its rollout bucket is below the release's rollout percentage or the release is critical, and MUST derive the bucket from a salt that never leaves the host.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test

spec[update.install.package-manager]
A Vapor program installed by a package manager MUST NOT replace its own files, and MUST instead tell the person that a release is available and how their package manager updates it.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core, mac, browser
- evidence: test
- critical: yes

## Restarting the daemon

spec[update.daemon.idle-restart]
An update MUST NOT restart the daemon while any session is live, and MUST NOT end a session to restart it.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
- critical: yes

spec[update.daemon.restart-when-idle]
The daemon MUST restart into a pending update only after the idle period that decision 1401 sets has passed with no live session, or when the person asks it to restart.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test

## The feature list

The daemon's feature list, at one route in the first route version, is the list that `naming.compat.features` requires. `naming.compat.features-route` places it, and `naming.compat.new-routes+2` names it as the one route the first route version gains.

spec[update.daemon.pending-shown]
The daemon MUST publish any pending update and its count of live sessions beside its feature list.
- status: proposed
- source: decisions/1401-signed-releases-and-idle-restarts.md
- applies: core
- evidence: test
