# Harnesses, switching, and rotation

A harness joins a client, a configuration folder, and the provider login it is signed in to, and a session can move between harnesses without becoming a new session. This file covers how harnesses are recorded, how a person or Vapor switches a session, and what happens at a usage limit.

## Harnesses and provider logins

Usage limits belong to the provider login, not to the harness, so two harnesses on one login share one set of meters.

spec[harness.provider.grouping]
Add Harnesses MUST group harnesses by provider.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac
- evidence: test, journey
- note: Owner, about onboarding: harnesses "should be grouped by supported Providers (Claude, Codex, Antigravity)."

spec[harness.provider.grouping-everywhere]
Every other surface that lists harnesses MUST also group them by provider.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core, tui, mac, ios
- evidence: test, journey

spec[harness.identity.not-fungible]
Two provider logins of one provider on one host MUST be two harnesses, each with its own identity, usage, and limits.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[harness.model.recorded+2]
A harness MUST be recorded with its provider, its client, its provider login, and either an isolated configuration folder or a managed or exclusive host slot.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

spec[harness.slot.exclusive-switching]
An exclusive-slot switch MUST enter an atomic switching state bounded by a 30-second lease watchdog, MUST verify that only the switching session holds an active lease on that slot before stopping the original client, and on any post-stop switch failure or daemon restart MUST recover by continuing or pausing the session rather than stranding the slot.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test, model
- critical: yes

spec[harness.quota.shared-meters]
When two harnesses are signed in to one provider login, Vapor MUST treat that login's usage meters as shared by both.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core, trail
- evidence: test
- note: The owner wrote that "each account controls a different harness". Letting several harnesses share one provider login departs from that one-to-one reading and waits on the owner.

spec[harness.abilities.offers]
Each harness MUST list its offers, and each offer MUST name its model, its efforts, and whether it bills beyond the plan.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

spec[harness.id.alias]
When a harness's id changes, Vapor MUST keep resolving the former id to that harness for as long as the harness exists.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test
- note: Forum relations, routing decisions, and mission settings store harness ids.

spec[harness.id.email-slug-default]
When Vapor enrolls or imports a new harness whose login gives an email address without an explicit id, Vapor MUST derive `<prefix>:<slug>` using `claude`, `codex`, or `agy` as `<prefix>`. Vapor MUST join the lowercased local part and domain (dropping the final top-level label when a dot is present) with a hyphen, normalize to ASCII letters, digits, and single hyphens with edge hyphens trimmed, and append `-2`, `-3`, and so on on collision.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test
- note: Wire and stored provider names stay unchanged; legacy `antigravity:local` harnesses keep resolving without creating duplicates on re-import.

spec[harness.id.rename-atomic]
Renaming a harness MUST atomically re-key active leases while preserving usage meters, readiness, holds, and facets. Vapor MUST refuse empty, whitespace-containing, or colliding target ids (including existing aliases), treat renaming to the same id as a no-op, and retain the former id as an alias under `harness.id.alias`.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

spec[harness.slot.partial-group-limit]
When an Antigravity harness carries an unexpired session-observed usage limit and a fresh native meter reading shows both five-hour and weekly Gemini windows not exhausted while only the third-party quota group is exhausted, Vapor MUST lift the harness-level session limit while keeping third-party fallback gated on the third-party meter. When a limit timestamp is recorded, the meter reading MUST be strictly newer, and holds set by a person MUST stay intact.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

spec[harness.credentials.file-backed-profile]
When Vapor starts Codex to sign in to or verify an isolated configuration folder, Vapor MUST pass `cli_auth_credentials_store="file"`. Credentials MUST stay inside that configuration folder and MUST NOT overwrite the host's shared credential store.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core, mac
- evidence: test
- critical: yes

spec[harness.readiness.device-limit]
When a provider refuses a harness because of a per-device limit, Vapor MUST show that state apart from a usage limit and MUST NOT wait for it to end.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core, tui, mac
- evidence: test

spec[harness.credentials.untouched]
Vapor MUST start each client unmodified and MUST NOT read, copy, or relay a provider credential.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test
- critical: yes

## Switching a session

A person, or an agent inside the session, can move a running session to another harness, another model, or both. The switch waits for the end of a turn and runs through the same protocol as rotation at a usage limit.

spec[session.switch.manual]
A person MUST be able to switch a running session to another harness, another model, or both.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey

spec[session.switch.same-session]
A switch MUST keep the session and its trail.
- status: accepted
- source: owner 2026-12-07
- applies: core, trail
- evidence: test, model

spec[session.switch.turn-end]
A manual switch MUST take effect at the end of a turn, unless the person asked to interrupt the turn.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: test, model

spec[session.switch.no-stale-stop]
Vapor MUST NOT stop the client a session is switching away from unless that client is still at a usage limit, or the switch is manual and that client is idle, and in both cases only if it has produced nothing since the switch began.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: model, test
- critical: yes

spec[session.switch.failure-not-needs-you]
A manual switch that cannot finish MUST leave the session on its harness and MUST NOT put the session in the needs you state.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: model, test

spec[session.switch.agent-no-costlier]
A switch that an agent asked for MUST NOT move its session to a more costly model set than the session's last routing decision chose.
- status: proposed
- source: decisions/0402-who-asked-from-ingress.md
- applies: core
- evidence: test
- critical: yes

spec[session.switch.mission-limits]
A switch of a session in a mission MUST stay within that mission's limits, whoever asked for it.
- status: proposed
- source: decisions/0402-who-asked-from-ingress.md
- applies: core
- evidence: test

## Commands to a running session

A switch reaches the running session through a stored command, which later carries other commands such as a fuel stop.

spec[session.commands.durable+2]
Every running wrapped session, whether standalone or in a mission, MUST receive `Vapor:` notices, rotations, manual switches, fuel stops, and inline answers through one ordered, durable wrapper inbox stored until the wrapper reports the outcome or the command expires. Every typed inbox payload MUST validate under `typed-prompt.refuse-control` by refusing invalid or spoofed-prefix messages as a whole rather than stripping characters or prefixes, and delivery MUST verify an active lease and an idle prompt screen.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: test, model
- critical: yes

spec[session.switch.unsupported-refused]
When a session cannot receive commands, Vapor MUST refuse a switch request for it with a reason and MUST NOT store the request.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: test
- note: Sessions started by a release without the command channel cannot receive commands.

## Text Vapor types into a session

Vapor sometimes types text into a running harness's terminal as if the person typed it: a handoff prompt, an inbox message, or the sentence that continues a session. Typed text reaches the harness as keys, so Vapor refuses text that is not plain text rather than cleaning it.

spec[typed-prompt.one-line]
Vapor MUST join a typed prompt's lines into one line before typing it, counting a carriage return alone as a line break, so that no line break reaches the harness as the key that submits a turn.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test
- critical: yes

spec[typed-prompt.refuse-control]
Vapor MUST refuse a typed prompt as a whole, typing none of it, when it holds a control character other than a tab, a character that reorders, reshapes, or hides a span of text (a bidirectional embedding, override, or isolate, a deprecated format control, or an interlinear annotation), or a line or paragraph separator.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test
- critical: yes

spec[typed-prompt.tab-space]
Outside a bracketed paste, Vapor MUST type each tab in a typed prompt as one space.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test

spec[typed-prompt.tag-flags]
Vapor MUST refuse a typed prompt that holds a tag character outside the three subdivision flags that Unicode recommends for general use.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test
- critical: yes

spec[typed-prompt.length]
Vapor MUST refuse a typed prompt longer than a fixed limit once its lines are joined.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test

spec[typed-prompt.copied-data]
Text copied from a screen MUST reach an agent in a typed prompt only inside a quoted block that marks it as data, with its zero-width characters and its tag characters outside the three recommended flags replaced.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test
- critical: yes
- note: Zero-width characters stay allowed in text the person or Vapor wrote, because several scripts and emoji sequences need them.

spec[typed-prompt.refusal-shown]
When Vapor refuses a typed prompt, it MUST record the refusal with its reason where the person can see it: as the session's needs-you error, as the outcome of the inbox message, or as a hold on the continuing session.
- status: proposed
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md
- applies: core
- evidence: test

## Rotation at a usage limit

Rotation is the switch Vapor starts by itself when a session meets a usage limit. It walks the fallback order stored with the session's routing decision and never moves to a more costly model set.

spec[session.rotation.at-limit]
When a session meets a usage limit, Vapor MUST switch it to another harness by the routing rules.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- note: This holds for sessions in a mission too.

spec[session.rotation.shared-quota]
When a session meets a usage limit, Vapor MUST NOT switch it to another harness that is signed in to the same provider login.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

spec[session.rotation.none-left]
If no candidate is left when a session outside a mission meets a usage limit, the session MUST enter the needs you state and show when the limit resets.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core, tui, mac, ios
- evidence: test
- note: Inside a mission, `mission.session.limit-pause` applies instead.
