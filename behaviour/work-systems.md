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
