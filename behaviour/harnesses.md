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

spec[harness.model.recorded]
A harness MUST be recorded as a client, a configuration folder, and the provider login it is signed in to, and MUST name its provider.
- status: proposed
- source: decisions/0002-harness-provider-client-vendor.md
- applies: core
- evidence: test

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

spec[session.commands.durable]
A command sent to a running session MUST be stored until the session reports its result or the command expires.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: test

spec[session.switch.unsupported-refused]
When a session cannot receive commands, Vapor MUST refuse a switch request for it with a reason and MUST NOT store the request.
- status: proposed
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- applies: core
- evidence: test
- note: Sessions started by a release without the command channel cannot receive commands.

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
