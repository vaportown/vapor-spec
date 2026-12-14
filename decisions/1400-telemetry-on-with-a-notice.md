# 1400. Telemetry is on by default, shown once, and holds enumerated values only

## Status

accepted

## Context

Vapor has no measure of how many people run it, which commands fail, or which releases crash. On 2026-12-09 the owner chose usage telemetry and crash reports that are on by default, shown in a one-time notice before the first event leaves the host, and easy to turn off. The owner also chose that a person signed in with a vapor.town account is identified only by its opaque id, never by email address or name.

Several records promise what stays on the host. Decision 0401 called the on-device scorer a grader for which "nothing leaves the machine": that promise is about prompt text, and decision 0912 has since replaced its grader order. Decisions 0505 and 0804 class what may cross the relay: query results by data class, and wire keys by the redaction table. Decisions 0305 and 1207 refer to "Vapor's public privacy wording" without naming where it lives. Telemetry is a new flow off the host, and it has to fit all of these.

## Decision

Every Vapor program that a person installs sends telemetry: the CLI and daemon, the macOS, Windows, and Linux desktop apps, Vapor Browser, and the iOS and Android apps. vapor.town sends its own server events about sign-in, billing, pairing, and deletion, keyed by the vapor.town account's opaque id. Those events describe what happened on vapor.town, so a device's telemetry setting does not stop them.

- **Notice before the first event.** Telemetry starts on, and nothing is sent until the program has shown the notice once. The CLI shows it on the first run with a terminal attached, and an app shows it at first launch. A run without a terminal before the notice has been shown sends nothing.
- **Opt-outs.** A command and a setting turn telemetry off, and the state lives in one file per host or device that every Vapor program there reads. Each of these also turns it off, checked at every start: `VAPOR_TELEMETRY_DISABLED=1`, `DO_NOT_TRACK` set to a true value, `CI` set, a debug or test build, a build that the official release workflow did not produce, and platform enterprise MDM or managed policy settings (`DisableTelemetry` in the `town.vapor` managed preference domain on macOS and iOS, Group Policy or MDM registry policy `Software\Policies\Vapor\DisableTelemetry` on Windows, `/etc/vapor/policy.toml` on Linux, and Android `RestrictionsManager` managed app restrictions). `VAPOR_TELEMETRY_DEBUG=1` prints each event locally and sends nothing. vapor.town can turn telemetry off for every program at once, and a program that cannot read that setting keeps its last known one.
- **What may leave the host.** Each event has a name from a fixed list and properties from a fixed list for that event. Every value is an enumerated value, a version or build, a duration bucket, a time, a salted hash of a grouping key, or an id: the install id, the vapor.town account's opaque id, or the event's own random id. The salt stays on the host. A crash report also carries its scrubbed message and stack frames, as described below. Program name, version, build, release channel, operating system with major and minor version, architecture, and install method are on every event.
- **What never leaves the host.** Free text, prompts, terminal content, session content, file paths, repository, host, and branch names, command-line argument values, email addresses, names, and credentials. No telemetry event carries a key that the redaction table of decision 0804 lists, under any of its names and in any class, and no event carries a value read from a named query result of decision 0505. Trail content relay does not change this.
- **Identity.** Without a vapor.town account, events carry a random install id and create no person profile. On sign-in, the program links the install id to the vapor.town account's opaque id once, then sends that id while signed in. On sign-out it sends a sign-out event, replaces the install id, and returns to anonymous events.
- **Crash reports.** A crash report carries the error type, a scrubbed message of at most one kilobyte, a fingerprint, and stack frames as module and function names with no absolute path. Scrubbing replaces home directories with `~` and removes email addresses, bearer tokens, API keys, JWTs, passwords, cloud keys, and credentials embedded in URLs.
- **One destination.** Programs send telemetry only to vapor.town. vapor.town drops any event or property outside the allowlist, removes the sender's network address, turns off location lookup, and forwards the rest to the analytics service (PostHog) without the sender's address or cookies. It answers at once and forwards in the background.
- **Public wording.** "Vapor's public privacy wording" in earlier records is the page at `https://vapor.town/privacy`. It lists every telemetry event and property, every opt-out, and where each kind of text that earlier records name is kept. It also lists the server events, which a device's telemetry setting does not stop, and the update check of decision 1401, which runs with telemetry off: what it sends, what vapor.town logs from it, and its GitHub fallback. It states what deleting a vapor.town account leaves with the analytics service and with Stripe.

Telemetry is a separate flow, not a fifth data class. Data classes say what a query result may send through the relay, and the redaction table says which keys may leave at all. Telemetry reads neither: it is built only from its own allowlist, and the allowlist names no key from either.

## Alternatives

- **Off until the person opts in.** The owner chose on by default. Opt-in telemetry measures only the people who find the setting.
- **Send to the analytics service directly.** Every client would hold the project key, send the person's network address to a third party, and need a new network destination. A proxy on vapor.town keeps one destination and one place to enforce the allowlist.
- **Add a telemetry class to the redaction table.** The table lists keys that carry paths and content, and telemetry must carry none of them. A class would invite a key into telemetry that the table exists to keep out.
- **Identify a signed-in person by email address.** The owner ruled it out. The opaque id joins events without naming anyone.
- **A crash reporter with its own service.** Another destination and another vendor holding stack traces.

## Consequences

- Each program needs the consent file, the notice, and the opt-out checks before it sends its first event.
- The allowlist lives in two places that must agree: the event builder in each program and the filter on vapor.town. A test on each side checks events against the same list.
- Decision 0401's "nothing leaves the machine" means no prompt text leaves the host. Telemetry never carries prompt text, so the promise holds.
- `https://vapor.town/privacy` must name telemetry before the first release that sends it.
