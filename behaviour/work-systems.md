# Work systems and Fuel comparisons

A work system describes how a person does a repeatable job. A library entry can show how to run one using a mission definition. A mission keeps its identity when a session hands work to its successor.

## From a library entry to a running mission

spec[mission.system.library]
The work systems library MUST pair each reusable example with its definition or program and a diagram of the work.
- status: accepted
- source: owner 2026-12-10
- applies: core, web
- evidence: test

spec[mission.system.example]
A library entry presented as runnable MUST identify the released host command that runs it and a fixture with an observable result.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: core, web
- evidence: test, journey

spec[mission.system.diagram]
Every renderer of a system diagram MUST preserve the identities of its steps, the direction of its edges, and the conditions for branches and joins in both graphical and text form.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: core, web, mac, ios, tui
- evidence: test

## Reading Fuel at a glance

A half-filled comparison ring places the work around the middle of its comparison group. A mission can sit high in that distribution and still have ample Fuel left. Its budget uses the units of the limit.

spec[fuel.gauge.granularity]
When showing usage for a turn, chapter, session, or mission, Vapor MUST show how that usage compares with observations at the same level.
- status: accepted
- source: owner 2026-12-10
- applies: trail, trail-ui, tui
- evidence: test, journey

spec[fuel.gauge.shape]
A summary row showing relative Fuel MUST place a bottom-open ring in its leading margin with a muted track and a brighter arc for usage.
- status: accepted
- source: owner 2026-12-10
- applies: ui, trail-ui
- evidence: journey

spec[fuel.gauge.meaning]
The accessible description of relative Fuel MUST give the absolute amount, comparison group, sample count, and percentile when available.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: ui, trail-ui
- evidence: test, journey

spec[fuel.gauge.unknown]
A gauge with incomplete pricing or too little history for a comparison MUST identify the missing information and omit the relative fill.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: trail, trail-ui
- evidence: test, journey

spec[fuel.gauge.budget]
When a mission has a Fuel limit, Vapor MUST label its charged amount and limit separately from its historical percentile.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: core, trail-ui
- evidence: test, journey

## Learning from earlier work

spec[fuel.estimate.evidence]
A Fuel forecast for planned work MUST identify comparable past work, its typical Fuel use, and the spread of that usage.
- status: accepted
- source: owner 2026-12-10
- applies: trail
- evidence: test

spec[fuel.estimate.validation]
Before presenting a forecast as predictive, Vapor MUST evaluate it on later work using only facts available when each forecast would have been made.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: trail
- evidence: test

spec[fuel.estimate.quality]
Vapor MUST distinguish an observed check result, an explicit acceptance, and a sampled model judgment when reporting the quality of completed work.
- status: proposed
- source: decisions/2400-personal-work-systems-and-fuel.md
- applies: trail
- evidence: test

## System missions

A system mission does work such as summarizing a finished turn. An operator can inspect a particular run and its overhead. A request to read a provider's remaining quota has no model work to admit.

spec[mission.system.scope]
A system mission that runs a model MUST identify its purpose, the source revision it serves, the input it may read, and the result it may write. It MUST NOT enqueue work from its own output or from another system run by default.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core, trail
- evidence: test

spec[mission.system.rotation]
For a purpose eligible for small-model rotation, Vapor MUST visit eligible model families in a stable round-robin order. A family gets one place regardless of how many logins serve it. A family is eligible only if its tools, data access, model tier and vendor permissions satisfy the purpose.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core
- evidence: test

spec[mission.system.admit]
A model run MUST reserve capacity and a bounded amount of Fuel before dispatch. The host MUST commit its reservation, input revision, selected model, rotation cursor, and idempotency key together. An unknown cost bound, exhausted budget, unavailable harness, or missing grant MUST keep the work pending.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core
- evidence: test, budget

spec[mission.system.rex]
When a system run needs a Rex pane, Vapor MUST label it with the purpose and source mission, retain unfinished or paused work, and close only that run's pane after it has confirmed a terminal result and persisted the receipt.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core, mac
- evidence: journey

spec[mission.system.receipt]
The local receipt of a system run MUST distinguish the source revision, purpose, selection policy, model, outcome, and actual priced usage or the reason usage is unknown. Receipts for comparison MUST omit prompts, summaries, answers, private labels, paths, provider identifiers for people, and credentials.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core, trail
- evidence: test

spec[mission.system.replay]
An observation or replay MUST NOT dispatch a model, claim a reset, charge Fuel, open a pane, or advance the live cursor. It MUST record which inputs and policy version produced each proposal. A live run MUST separately pass current admission checks.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core
- evidence: test, journey
