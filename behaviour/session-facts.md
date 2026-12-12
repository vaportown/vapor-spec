# Session facts

Vapor takes facts from a session's trail without a model: the projects a session worked in, the model family and effort of each turn, each turn's fuel at dated prices, and the aggregates that compare one session with all of a person's sessions. Links and forge references are in `trail.md`. This file covers projects, models and effort, prices and fuel, and session aggregates.

## Projects

spec[session.project.main-by-pr]
The main project of a session MUST be the project in which the session opened or pushed to the most pull requests.
- status: accepted
- source: owner 2026-12-08
- applies: trail, core
- evidence: test

spec[session.project.fallback-order]
When pull requests do not decide the main project, Vapor MUST decide by commits and pushes, then edited files, then forge references, then the working folder, then the earlier choice, then the smallest project id.
- status: proposed
- source: decisions/1005-main-project-by-ordered-signals.md
- applies: trail, core
- evidence: test

spec[session.project.per-turn]
Each turn MUST have a main project chosen by the same rule over that turn's work.
- status: proposed
- source: decisions/1005-main-project-by-ordered-signals.md
- applies: trail
- evidence: test

spec[session.project.all-kept]
Vapor MUST keep every project a session touched, with the counts that ranked it.
- status: proposed
- source: decisions/1005-main-project-by-ordered-signals.md
- applies: trail
- evidence: test

spec[session.project.identity]
A project MUST have the same id on every host and clone, and a fork or a renamed repository that shares history with a known project MUST resolve to that project.
- status: proposed
- source: decisions/1004-project-id-from-remote-joined-by-history.md
- applies: trail, core
- evidence: test

spec[session.project.provisional]
A folder with no commit and no forge remote MUST get a provisional project id, and that id MUST join the project's lasting id when a commit or remote appears in the same folder.
- status: proposed
- source: decisions/1004-project-id-from-remote-joined-by-history.md
- applies: trail, core
- evidence: test

spec[session.project.probe-local]
Vapor MUST learn a folder's repository, remotes, and packages from local files only, and MUST record what it learned in the trail.
- status: proposed
- source: decisions/1004-project-id-from-remote-joined-by-history.md
- applies: trail, core
- evidence: test
- critical: yes

spec[session.project.path]
Vapor MUST give each turn and session a secondary path: the deepest folder of the main project that holds more than half of the files the work changed, with the package that encloses it when there is one.
- status: proposed
- source: decisions/1006-secondary-path-by-majority.md
- applies: trail
- evidence: test

## Models and effort

spec[session.model.family]
Vapor MUST name a model by its family, without its version.
- status: accepted
- source: owner 2026-12-08
- applies: trail, trail-ui, mac, ios, tui
- evidence: test

spec[session.model.older-marked]
When a turn ran on an older version of its family than the newest version Vapor knew of when the turn started, Vapor MUST mark the turn and say why.
- status: proposed
- source: decisions/1008-older-version-judged-at-turn-time.md
- applies: trail
- evidence: test

spec[session.model.latest-evidence]
Vapor MUST treat as a family's newest version the highest version that its catalog, a harness's offers, or any recorded model call has shown, from the moment it first did.
- status: proposed
- source: decisions/1008-older-version-judged-at-turn-time.md
- applies: trail, core
- evidence: test

spec[session.model.no-guess]
When Vapor cannot place a model id in a family, it MUST show the model id whole and MUST NOT guess a family.
- status: proposed
- source: decisions/1007-families-from-vapor-catalog.md
- applies: trail
- evidence: test

spec[session.model.new-family-data]
A new model family MUST reach every surface through data, with no code change.
- status: proposed
- source: decisions/1007-families-from-vapor-catalog.md
- applies: trail, core
- evidence: test

spec[session.model.effort-recorded]
Vapor MUST record the effort of each model call it can observe, on Vapor's effort scale, and MUST record an effort it cannot observe as unknown.
- status: proposed
- source: decisions/1009-effort-on-one-absolute-scale.md
- applies: trail
- evidence: test

## Prices and fuel

spec[fuel.price.catalog]
Vapor MUST take list prices from the public models.dev catalog.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[fuel.price.dated]
Vapor MUST price each turn with the newest price snapshot in effect when the turn started, so that a later price change does not change an earlier turn's fuel.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: trail, core
- evidence: test

spec[fuel.price.vendor-list]
Vapor MUST price a model call at the vendor's own list price, also when the harness bills the call to a plan.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: trail
- evidence: test

spec[fuel.price.offline]
Vapor MUST price fuel with no network, from the snapshot shipped with its release.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: trail, core
- evidence: test

spec[fuel.price.quarantine]
Vapor MUST NOT apply a fetched price snapshot that sets a vendor price to zero, removes a model in recent use, or changes a price several times over, until the person accepts it.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: trail, core
- evidence: test

spec[fuel.price.refresh-no-data]
A price refresh MUST NOT send any session data or model id.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: core
- evidence: test
- critical: yes

spec[fuel.price.effort-in-id]
A model id that carries an effort level MUST be priced at its base model's rate when the vendor lists one rate for every effort that model offers.
- status: proposed
- source: decisions/1010-prices-dated-by-turn.md
- applies: trail
- evidence: test

spec[fuel.turn.recorded]
Vapor MUST record the fuel of each turn.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[fuel.turn.lanes]
A turn's fuel MUST include the fuel of every lane the turn started.
- status: proposed
- source: decisions/1011-active-time-as-union.md
- applies: trail
- evidence: test

## Session aggregates

spec[session.stats.figures]
For each session Vapor MUST keep its number of turns, its total fuel, the up to three model families with the largest share of its fuel, and its active time.
- status: accepted
- source: owner 2026-12-08
- applies: trail, core
- evidence: test

spec[session.stats.active-time]
A session's active time MUST be the length of the union of its turns' working intervals across all lanes, without the waits for the person inside turns and without the pauses between turns.
- status: proposed
- source: decisions/1011-active-time-as-union.md
- applies: trail
- evidence: test

spec[session.stats.turn-relative]
Vapor MUST state each turn's fuel relative to the other turns of its session.
- status: accepted
- source: owner 2026-12-08
- applies: trail, core
- evidence: test

spec[session.stats.all-sessions]
Vapor MUST state a session's turns, fuel, and active time relative to all sessions, on every host the person uses.
- status: accepted
- source: owner 2026-12-08
- applies: trail, core
- evidence: test

spec[session.stats.spread]
For a session's turns, fuel, and active time, Vapor MUST supply the session's value, the median and the 90th percentile of all sessions, and the session's percentile rank among them.
- status: proposed
- source: decisions/1012-stats-spread-from-sketches.md
- applies: trail, core
- evidence: test

spec[session.stats.mergeable]
Each host's aggregate MUST merge with other hosts' aggregates without counting a session twice, with counts, sums, and maxima exact and ranks and percentiles within one percent.
- status: proposed
- source: decisions/1012-stats-spread-from-sketches.md
- applies: trail, core
- evidence: test

spec[session.stats.population]
The sessions compared MUST exclude managers and graders, and MUST NOT include Vapor's own helper calls.
- status: proposed
- source: decisions/1012-stats-spread-from-sketches.md
- applies: trail
- evidence: test

spec[session.stats.fast]
Vapor MUST answer one session's stats from a store of fifty thousand sessions within the budget the repository sets.
- status: proposed
- source: decisions/1012-stats-spread-from-sketches.md
- applies: core
- evidence: budget

## Progress and waiting

spec[session.progress.due-witness]
Vapor MUST identify the outstanding action, attempt, expected result, applicable deadline, and source of evidence before classifying its runnable time as overdue.
- status: proposed
- source: decisions/1015-observe-an-outstanding-action.md
- applies: core, trail
- evidence: test

spec[session.progress.coverage]
Vapor MUST count known runnable time, overdue runnable time, expected person and external waits, and unknown coverage separately, scoped to the same action and monotonic clock epoch.
- status: proposed
- source: decisions/1015-observe-an-outstanding-action.md
- applies: core, trail
- evidence: test

spec[session.progress.reconnect]
A reader MUST use a current observation to resume after a gap, preserve uncertainty about the missing interval, and count a repeated observation at most once.
- status: proposed
- source: decisions/1015-observe-an-outstanding-action.md
- applies: core, trail
- evidence: test

spec[session.progress.no-effect]
Observing an overdue action MUST NOT itself authorize an answer, another model call, a retry, or a change to session permissions.
- status: proposed
- source: decisions/1015-observe-an-outstanding-action.md
- applies: core, trail
- evidence: test
