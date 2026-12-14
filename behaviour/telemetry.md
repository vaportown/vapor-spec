# Telemetry

Telemetry is the usage events and crash reports that Vapor programs send to vapor.town. It is on by default, sends nothing until the person has seen a notice once, and carries only listed events with enumerated values. Decision 1400 explains each choice, and `https://vapor.town/privacy` lists every event and property for the public.

## Consent and the notice

Every Vapor program on a host reads one consent file. The notice is shown once per host, by whichever program runs first with a person in front of it.

spec[telemetry.consent.default-on]
Telemetry MUST be on by default.
- status: accepted
- source: owner 2026-12-09
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test

spec[telemetry.consent.notice-first]
A Vapor program MUST NOT send any telemetry event until the telemetry notice has been shown to the person once.
- status: accepted
- source: owner 2026-12-09
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test, journey
- critical: yes

spec[telemetry.consent.notice-interactive]
The CLI MUST show the telemetry notice only on a run with a terminal attached, and a run without one before the notice has been shown MUST send nothing.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core
- evidence: test
- critical: yes

spec[telemetry.consent.opt-out]
A person MUST be able to turn telemetry off with one command in the CLI and one setting in each app, and the choice MUST hold for every Vapor program on the host.
- status: accepted
- source: owner 2026-12-09
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test

## Overrides

The environment, the build, and enterprise MDM or OS managed policies across macOS, Windows, Linux, iOS, and Android can each turn telemetry off. Decision 1400 lists them, along with debug output and the switch on vapor.town.

spec[telemetry.consent.overrides+2]
While any telemetry override in the environment, the build, or platform enterprise MDM or managed policy settings across macOS, Windows, Linux, iOS, and Android is set, a Vapor program MUST send no telemetry, whatever the consent file says.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

spec[telemetry.consent.debug-local]
While telemetry debug output is turned on, a Vapor program MUST print each event on the host and MUST send none.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test

spec[telemetry.consent.remote-off]
When vapor.town turns telemetry off, every Vapor program MUST stop sending, and a program that cannot read that setting MUST keep the last setting it read.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test

## What an event may carry

An event has a name from a fixed list and properties from a fixed list for that name. The allowlist is the same in every program and in the filter on vapor.town.

spec[telemetry.event.allowlist]
A Vapor program MUST send only events whose names are on the telemetry allowlist, with only the properties the allowlist names for each event.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test
- critical: yes

spec[telemetry.event.enumerated]
Every property value in a telemetry event MUST be an enumerated value, a version or build, a duration bucket, a time, a salted hash, the install id, the vapor.town account's opaque id, or the event's own random id. No value MUST be free text, except a crash report's scrubbed message and stack frames under `telemetry.crash.scrubbed` and `telemetry.crash.frames`.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test
- critical: yes

spec[telemetry.event.never-content]
A telemetry event MUST NOT carry session content, prompts, terminal content, file paths, repository, host, or branch names, command-line argument values, email addresses, names, or credentials.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test
- critical: yes

## Telemetry and the data classes

Telemetry is not a data class. It is built only from its own allowlist, so the data class rules of named queries and the redaction table never admit a value into it.

spec[telemetry.event.no-redaction-keys]
The telemetry allowlist MUST NOT name any key that the redaction table lists, under any of its names and in any class.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser, web
- evidence: test
- critical: yes

spec[telemetry.event.no-query-results]
A telemetry event MUST NOT carry a value read from a named query result, whatever the query's data class and whether trail content relay is on or off.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

## Hashes and daily counts

A grouping key that must not be revealed is sent as a hash salted on the host.

spec[telemetry.event.salt-stays]
The salt that a Vapor program hashes grouping keys with MUST NOT leave the host.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

spec[telemetry.event.daily-once]
A Vapor program MUST send its daily active event at most once per day, counted in UTC, for each install.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test

## Identity

spec[telemetry.identity.opaque-id-only]
While a person is signed in with a vapor.town account, telemetry MUST identify them only by the vapor.town account's opaque id, and MUST NOT carry their email address or name.
- was: telemetry.identity.vapor-id-only
- status: accepted
- source: owner 2026-12-09
- applies: core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test
- critical: yes

spec[telemetry.identity.anonymous]
While no vapor.town account is signed in, telemetry MUST carry only the install id as its identity and MUST NOT create a person profile.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test

spec[telemetry.identity.link-once]
When a person signs in with a vapor.town account, a Vapor program MUST link its install id to the vapor.town account's opaque id once, and then send the opaque id while signed in.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test

spec[telemetry.identity.sign-out-rotates]
When a person signs out, a Vapor program MUST replace its install id before it sends another anonymous event.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test

spec[telemetry.identity.re-enable-rotates]
When telemetry is turned back on or reset, a Vapor program MUST replace its install id and its salt.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test

## Crash reports

spec[telemetry.crash.frames]
A crash report MUST carry stack frames as module and function names only, with no absolute path.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

spec[telemetry.crash.scrubbed]
Before a crash report leaves the host, its message MUST have home directories, email addresses, and credentials removed, and MUST be cut to the length decision 1400 sets.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

## The proxy on vapor.town

spec[telemetry.proxy.only-destination]
A Vapor program MUST send telemetry only to vapor.town and never to the analytics service directly.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: core, tui, mac, windows, linux, ios, android, browser
- evidence: test
- critical: yes

spec[telemetry.proxy.filter]
vapor.town MUST drop every event and property outside the telemetry allowlist before it forwards a batch.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test
- critical: yes

spec[telemetry.proxy.no-address]
vapor.town MUST NOT forward the sender's network address, cookies, or a location derived from them to the analytics service.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test
- critical: yes

spec[telemetry.proxy.server-events]
The events vapor.town sends about sign-in, billing, and pairing MUST identify the person only by the vapor.town account's opaque id.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test

## Public wording

Earlier records refer to "Vapor's public privacy wording". That wording is the privacy page on vapor.town.

spec[telemetry.privacy.page]
The privacy page on vapor.town MUST list every telemetry event, every property it may carry, and every way to turn telemetry off.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test

spec[telemetry.privacy.server-events]
The privacy page on vapor.town MUST list the events vapor.town sends about a vapor.town account and say that a device's telemetry setting does not stop them.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test

spec[telemetry.privacy.update-check]
The privacy page on vapor.town MUST say that the update check runs while telemetry is off, what it sends, what vapor.town logs from it, and that it falls back to GitHub.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test

spec[telemetry.privacy.deletion]
The privacy page on vapor.town MUST say what deleting a vapor.town account leaves with the analytics service and with the billing provider.
- status: proposed
- source: decisions/1400-telemetry-on-with-a-notice.md
- applies: web
- evidence: test

## Local Health

Development measurements have separate controls and storage from usage telemetry.

spec[health.development.local]
Development measurements MUST require local opt-in and MUST NOT enter product telemetry, Field sync, public packages, or paired content by default.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, ui
- evidence: test
- critical: yes

spec[health.development.revisions]
Vapor MUST attribute development measurements to the emitting version and start a separate comparison window when that version changes.
- status: accepted
- source: owner 2026-12-12
- applies: core
- evidence: test

spec[health.sample.evidence]
Every Health measure MUST identify its scope, observation window, and available evidence. Missing evidence MUST remain distinct from zero.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, ui, mac, ios, tui
- evidence: test

spec[health.review.outcomes]
Vapor MUST count a request once and distinguish automatic resolution, intervention, withdrawal, and failure. An escalation alone MUST NOT count as a denial.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core
- evidence: test

spec[health.session.work]
Vapor MUST separate observed tool time, model time, unclassified active time, and pauses without counting overlapping intervals twice.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core
- evidence: test

spec[health.inference.throughput]
An inference rate MUST use the measured output token count and generation time for the same harness, model, and interval.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test

spec[health.delivery.outcomes]
Vapor MUST distinguish a dispatch or switch attempt from its confirmed success, failure, or missing confirmation. Terminal redraws MUST NOT count as generated tokens.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core
- evidence: test

spec[health.fuel.purpose]
A report of system and requested work MUST count each measured fuel debit once and distinguish an unknown purpose.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core, trail
- evidence: test

spec[health.measurement.content]
Development samples MUST be bounded and MUST exclude prompts, answers, command arguments, paths, credentials, and private reasoning.
- status: proposed
- source: decisions/2500-health-from-observed-outcomes.md
- applies: core
- evidence: test
- critical: yes
