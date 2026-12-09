# Ultra mode

Ultra mode sets a session's harness up to do the work in parallel: a lead splits the work, starts lanes that run at the same time, and integrates what they return. Vapor reaches it through each client's own mechanism, asks for mid-tier models throughout, and bounds it with an ultra mode size, a per-login limit, and fuel.

## Turning ultra mode on

A person can turn ultra mode on for a one-off session, a mission's manager can turn it on for a session it starts, and the router can turn it on from the parallel grade.

spec[session.ultra.parallel]
On every harness, turning ultra mode on MUST set the harness up so that the session's lead can start lanes that run at the same time, through the client's own mechanism or, where it has none, through effort and prompting.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey
- note: Owner: "the equivalent in antigravity (through setting effort and prompting, or whatever is required in the harness)".

spec[session.ultra.unavailable]
When a harness cannot run ultra mode, Vapor MUST refuse ultra mode on it with the reason and MUST list the limit among the harness's abilities.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core, tui, mac
- evidence: test
- note: Decision 0407 names managed Codex harnesses as the one such case today, because no lane limit can be set on them. Any such harness departs from `session.ultra.parallel`, so the list waits on the owner.

spec[routing.ultra.one-off]
A person MUST be able to start a one-off session in ultra mode.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, ios
- evidence: test, journey

spec[routing.ultra.mission]
Ultra mode MUST be a built-in mode of missions, and a mission's manager MUST be able to turn it on for a session it starts.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: `manager.decision.limited` holds a manager to the ultra mode size its mission allows.
- note: Open question for the owner: with routing as scoped settings, ultra mode for a mission's sessions is the mission's ultra routing setting rather than a mode the manager turns on. Until the owner rules, this statement stands as written (decision 1803).

spec[routing.ultra.config]
Ultra mode MUST have its own routing configuration, which the router applies to every session in ultra mode.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Owner: ultra mode "should be a particular built-in mode of missions, and a specific routing configuration." `routing.rule.ultra` is the rule it starts from.

spec[routing.ultra.scale]
A manager MUST be able to scale a mission's parallel work up or down by naming, for each session it starts, a relative effort and whether ultra mode is on.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Owner: "prompting for a relative level of effort, and specifying ultra mode, should be enough".

spec[routing.ultra.size]
A manager MAY also name, for a session it starts in ultra mode, an ultra mode size or a step up or down from the last one.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core
- evidence: test

spec[routing.ultra.auto]
The router MAY turn ultra mode on from the parallel grade.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.ultra.person-pin]
When a person names ultra mode on or off for a session, the router MUST NOT change that choice.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test
- note: `manager.decision.ultra-pin` is the same rule for a manager's choice.

## When the router may turn it on by itself

Ultra mode multiplies usage, so the router acts on its own only with a confident grade from a model grader and on a client whose mechanism passed a live test.

spec[routing.ultra.needs-confidence]
The router MUST NOT turn ultra mode on by itself from a low-confidence grade or from a grade that a keyword rule produced.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test

spec[routing.ultra.qualified]
The router MUST NOT turn ultra mode on by itself for a client whose ultra mode mechanism has not passed a live test.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core
- evidence: test, journey

## Models and limits

spec[routing.ultra.mid-tier]
While a session is in ultra mode, Vapor MUST ask its client to run the lead and every lane on models from the mid-tier model set.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey

spec[session.ultra.lane-models-recorded]
The trail MUST record which models the lanes of a session in ultra mode ran on.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core, trail
- evidence: test

spec[session.ultra.cap]
A session in ultra mode MUST have an ultra mode size, set in the client wherever the client has such a setting.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core
- evidence: test

spec[session.ultra.concurrent-limit]
Vapor MUST limit how many sessions in ultra mode run on one provider login at a time.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core
- evidence: test

## Fuel

Fuel budgets exist only in missions. The daemon's stop protocol for ultra mode is `mission.ultra.guard-in-turn`; where a client has its own spending cap, Vapor also sets it.

spec[session.ultra.fuel-guard]
While a session in ultra mode runs under a fuel budget on a client that has its own spending cap, Vapor MUST set that cap from the session's reserve.
- status: proposed
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- applies: core
- evidence: test
