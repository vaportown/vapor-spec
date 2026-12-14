# Definitions, rules, and settings

A mission's behaviour is a definition: a data document that Vapor can read, check, diff, show, and sync without running it. A definition holds rules, settings, child templates, views, grants, and optionally a program. A running mission is pinned to one definition version, and by default its own agents may change it within what it already holds. The host's global definition holds the person's host-wide settings, project sections, and standalone rules. This file covers definitions, self-change, settings over scopes, rules, and describe.

## Definitions

A definition version is named by the hash of its canonical bytes and is checked at save without running anything but a program's own fixtures.

spec[definition.data]
A mission's definition MUST be a data document that Vapor can read, check, diff, and show without running it.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[definition.hash]
A definition version MUST be named by the hash of its canonical bytes.
- status: proposed
- source: decisions/1506-definitions-are-data-pinned-by-hash.md
- applies: core
- evidence: test

spec[definition.pinned]
A running mission MUST run every step under the one definition version it is pinned to.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test, model

spec[definition.move.explicit]
A mission MUST move to another definition version only by an explicit move or an applied self-change, and only between steps.
- status: proposed
- source: decisions/1506-definitions-are-data-pinned-by-hash.md
- applies: core
- evidence: test, model

spec[definition.validated]
Vapor MUST check a definition when it is saved, without running any rule, program, or model, and refuse it with every problem located.
- status: proposed
- source: decisions/1506-definitions-are-data-pinned-by-hash.md
- applies: core
- evidence: test

spec[definition.default]
A mission with no definition of its own MUST run one conversation and finish when it ends.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

## Settings over scopes

Settings resolve from the farthest layer to the nearest: built-in defaults, the global definition, the session's project section, the mission's definition, its child template, the start's own arguments, and the session's overrides. The last three together are the session scope.

spec[definition.scopes]
Settings MUST resolve from the global, project, mission, and session scopes, the nearest winning per key, and Vapor MUST be able to say which scope won.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[settings.resolve.layers+2]
Vapor MUST resolve settings over seven ordered layers (built-in defaults, global, project, mission, child template, start arguments, and session overrides), merging objects key by key, replacing any other value whole, and applying every scope's fuel budgets together except on ephemeral missions under the built-in ephemeral definition with no rules or program of their own.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[settings.resolve.set-by]
For every resolved setting, Vapor MUST be able to name the layer that supplied it.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[settings.wider.fails-closed]
When Vapor compares a setting's value before and after a change to decide whether it is wider, any value it cannot read, order, or compute with MUST count as wider.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test
- critical: yes

spec[settings.scope.allowed]
Vapor MUST refuse at save an unknown setting, or a setting at a scope where it may not be set.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

## Self-change

Self-evolving missions are the default, and a mission can be set to ask the person before each change. A change a mission makes to itself is checked against what it holds, never widens it, and can be undone with one command.

spec[evolve.self-default+2]
A mission's own agents MUST be able to change its definition without asking unless the mission is set to ask, and some changes MUST still go to the person.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test
- note: Which changes go to the person is proposed: `evolve.limits.held`, `evolve.person-items-locked`, `evolve.agent-rules-bounded`, `evolve.flap-hold`, `placement.self.loosening-asks`, `routing.scope.spend-widening`, and `program.self-change.language` (decision 1608).

spec[evolve.ask]
A mission set to ask MUST turn each change its agents make into a Decision for the person, and apply it only on the person's answer.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[evolve.limits.held]
A change a mission makes to itself MUST NOT widen its grants or authority-bearing settings, change its evolve setting, reach another mission, a project, or the global definition, or change its program language; any such change MUST be a Decision for the person.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test, model
- critical: yes

spec[evolve.checked-against-held]
Vapor MUST check a mission's change to itself against the authority and settings the mission holds when it is checked, and again when a waiting change is applied.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test, model
- critical: yes

spec[evolve.next-event]
An applied self-change MUST take effect from the mission's next entry, never within the step that made it.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test, model

spec[evolve.author-recorded]
Every definition version MUST record its author, its author session, its reason, and its diff.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test

spec[evolve.revert-inverse]
A person MUST be able to undo a mission's change to itself with one command, recorded as a new version that keeps the person's later edits.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test

spec[evolve.person-items-locked]
A mission MUST NOT change or revert a rule or setting the person wrote unless the person marked it open.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test
- critical: yes

spec[evolve.agent-rules-bounded]
A rule an agent adds that acts outside Vapor MUST carry a rate limit and an end condition within a maximum the kernel sets, adding it MUST tell the person, and in a mission that is not kept adding it MUST need the person.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test
- critical: yes

spec[evolve.rate]
Vapor MUST limit how often a mission changes itself, and MUST hold a mission's self-changes for the person when it changes back and forth.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test

spec[evolve.flap-hold]
When a mission's self-changes return to an earlier version three times in a day, its later changes MUST wait for the person for a day.
- status: proposed
- source: decisions/1507-self-change-within-what-a-mission-holds.md
- applies: core
- evidence: test

## Rules

A trigger is now a rule in a definition. A rule in the global definition that runs a host command is a command rule; it keeps the trigger evaluator's semantics and stays outside the vocabulary of mission steps.

spec[rule.where.definition]
Every rule MUST live in exactly one definition: a mission's, or the host's global definition.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test

spec[rule.command.global-only]
Only a rule in the global definition MUST be able to run a command on the host, and Vapor MUST run that command confined, as a trigger's command is run.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test
- critical: yes

spec[rule.trigger.compatible]
The `vapor trigger` commands and the trigger routes MUST keep working for rules of the global definition, with the same request and response for every field a released version defined.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test

spec[rule.migrate.kept]
When Vapor moves stored triggers into the global definition, it MUST keep the stored triggers readable by the version it replaced for one release.
- status: proposed
- source: decisions/1800-triggers-become-rules.md
- applies: core
- evidence: test

## Describe

Everything has an address and can describe itself, to a person or an agent.

spec[describe.everything]
Every command, event kind, record kind, setting, grant family, Decision kind, rule, view, and mission MUST be listable and explainable from the product.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[describe.same-shape]
Every description MUST give a summary, a schema where one applies, its source, and the grants it requires.
- status: proposed
- source: decisions/1509-one-registry-that-describes.md
- applies: core
- evidence: test

spec[describe.why]
Vapor MUST be able to say why a mission did what it did last, from its journal.
- status: proposed
- source: decisions/1509-one-registry-that-describes.md
- applies: core
- evidence: test
