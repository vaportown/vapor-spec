# 1401. Updates come from a signed release manifest and restart the daemon only when idle

## Status

accepted

## Context

Vapor ships the CLI and daemon from GitHub Releases, through an install script, Homebrew, npm, and pip, and the Mac app through a disk image. Nothing tells a host that a newer release exists, and a release that turns out to be broken has no way to stop spreading. On 2026-12-09 the owner chose to ship an update check and self-update, after device token expiry and before telemetry. A daemon runs live sessions, and an update that restarts it mid-session would end the person's work.

Decision 0803 says a client learns what a daemon serves only from the feature list the daemon publishes, and that the first route version gains no route. The daemon already serves that list at `/v2/meta`, and a client treats a 404 there as a daemon that predates it.

## Decision

- **Update check.** A program asks `https://vapor.town/api/update/check` for the newest release of its product on its release channel, sending product, version, release channel, operating system, architecture, and install method. The request carries no install id, no vapor.town account id, and no cookie. vapor.town reads releases from GitHub, caches them for a few minutes, and adds a policy: a rollout percentage, a blocked list, a minimum supported version, and a critical flag. The policy is a file in the vapor.town repository, so only a reviewed change alters it. When vapor.town does not answer, the program reads the latest release manifest from GitHub. vapor.town logs the check's fields for daily counts, which also gives an anonymous count of active installs.
- **Release manifest.** Every release publishes a release manifest: version, tag, release channel, publish time, the daemon protocol range, and each artifact with its target, URL, SHA-256 digest, and size. Algorithm-tagged signatures (`<alg>:<sig>`, such as `ed25519:...` and `mldsa65:...`) over the manifest's exact bytes are published beside it. Verifiers ignore unrecognized `<alg>:` lines up to a fixed line cap and reject signature files exceeding that cap. The signing keys live only in the release workflow's protected environment. When required keys are absent, the release publishes no manifest, and self-update reports that no signed manifest exists and installs nothing.
- **Key ring.** Each program embeds a key ring that groups public keys by algorithm family, marking each family `required` or staged `optional`, and accepts a manifest only when it carries at least one valid signature from every `required` family. Within a family, a new key ships in a release before the release workflow starts signing with it, and an old key leaves the list only after every supported release carries its successor. Across families, a new post-quantum family ships first as `optional` under dual-signing and is promoted to `required` only after every non-EOL rollback target manifest has been retroactively co-signed with that family, so rolling back from a blocked release always verifies.
- **Install.** A program checks the signature, refuses a version that is not newer than the installed one, checks each artifact's digest, unpacks into a versions folder, and switches versions with one atomic link swap. It never installs a blocked version. A program running a blocked version rolls back to the newest older version kept on the host.
- **Rollout.** Each install keeps a random rollout seed on the host, separate from the telemetry salt, so turning telemetry off or resetting it does not move the install between rollout groups. The install derives a bucket from 0 to 99 from the seed and takes a release only when the bucket is below the rollout percentage or the release is critical. The seed never leaves the host, so the bucket cannot be linked to an install.
- **Apps.** The Mac app and macOS Vapor Browser update from a signed Sparkle appcast, Windows direct installs update through immutable versioned directories and a launcher shim (decision 2600), Linux installs update through native packages or signed archives (decision 2601), and no desktop app replaces its own files when a package manager or store (`Homebrew`, `winget`, Microsoft Store, `.deb`, `.rpm`, `Flatpak`) installed it. The iOS and Android apps update only through the App Store and Google Play, and ask the person to update when older than the minimum supported version that vapor.town reports.
- **Package managers.** A CLI install from Homebrew, npm, or pip never replaces its own files. It tells the person that a release is available and the command their package manager uses to update. Script installs default to automatic updates, and package-manager installs default to notify.
- **Opt-outs.** `VAPOR_DISABLE_UPDATES=1` turns updates off. `VAPOR_DISABLE_AUTOUPDATE=1` and `CI` stop background checks. The `[update] mode` setting takes `auto`, `notify`, or `off`. `VAPOR_UPDATE_URL` points the check at another base URL.
- **Daemon restarts.** An update never restarts the daemon while a session is live and never ends a session to restart. The daemon restarts into the new version when it has had no live session for 60 seconds, or when the person runs `vapor daemon restart`. Before restarting, `vapord` enters a draining mode (`update.daemon.quiesce-effects`) that refuses new mission steps, persists any in-flight unconfirmed effect receipt as `EffectStatus::Unknown` so post-restart recovery never double-executes non-idempotent side effects, and releases or hands over its listening sockets and store locks cleanly before the new process binds them.
- **Feature list.** The daemon's existing feature list at `/v2/meta`, the list decision 0803 requires, gains the daemon's version, its protocol range, any pending update, and its count of live sessions. The fields are added beside the feature names and change no existing field, and clients still gate only on feature names. A daemon that answers 404 there predates the list: a client treats it as serving no new routes and reads the version from `/v1/health` only to tell the person to update it. No route is added to the first route version.

## Alternatives

- **Trust HTTPS from GitHub alone.** A compromised release account or a replaced asset would reach every host. A signature from a key outside GitHub's storage limits that to the key holder.
- **One fixed public key.** A lost or leaked key would strand every installed program. A key ring lets a release add a key before retiring one.
- **Self-update every install, including package managers.** The package manager's records would disagree with the files on disk, and its next upgrade would fail or overwrite the update.
- **Restart the daemon on every update.** Live sessions would end mid-turn.
- **A new feature route in the first route version.** It would break decision 0803's rule that the first version gains no route, and the daemon already serves the list under the second version.

## Consequences

- The release workflow signs manifests, and every program embeds the key ring and verifies before it installs.
- A release can be held at a percentage, stopped by the blocked list, or pushed with the critical flag, each through a reviewed policy change.
- Decision 0803 holds unchanged: the update fields extend a route the second version already serves.
- Until the signing key is provisioned, self-update installs nothing and says why.
