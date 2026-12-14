# Routing

Routing chooses the harness, the model, the effort, and whether to use ultra mode for every session Vapor starts. The router filters the pool's offers, grades the work on three questions, applies a table of rules, picks a harness, writes a plan note, and stores its routing decision in the trail.

The owner frames routing as part of a wider aim: "abstract complexity away from the user as much as possible". A person who never opens the routing configuration still gets a sensible choice for every session.

## One router

spec[routing.router.single]
One router MUST choose the harness, the model, and whether to use ultra mode for every session that Vapor starts.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.router.effort]
The router MUST choose the effort for every session that Vapor starts.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test
- note: The owner's text names the harness, the model, and ultra mode as the router's choices. Effort is a design addition.

spec[routing.explain.output]
Vapor MUST be able to show, for a prompt and without starting a session, the grades, every candidate with its status and reason, the rule that fired, and the choice.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core, tui, mac
- evidence: test, journey

## Eligible offers

Before any grading, the router removes every offer that cannot run the work now, and keeps the reason for each. One filter comes from missions: `fuel.budget.metered-only`.

spec[routing.filter.extra-billing]
The router MUST NOT choose an offer that bills beyond its provider login's plan unless a person chose that offer.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test
- critical: yes

spec[routing.plugin.bounded]
A plugin that takes part in routing MUST NOT cause the router to choose an offer that is not eligible.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core, plugins
- evidence: test

## Who asked

Some choices need a person: an offer that bills beyond the plan, or a move to a more costly model set. Vapor works out who asked from how the request arrived, because an agent inside a session can reach every local route a person can.

spec[routing.caller.derived+2]
Vapor MUST derive whether a request came from a person, an agent, or Vapor itself from verified ingress credentials rather than request content. Same-host local-token requests over a Unix socket or loopback TCP MUST also verify that the peer process lies outside every session's process tree, while cryptographically or OS-isolated paired-surface credentials authenticate the person without same-host peer-process lookup.
- status: proposed
- source: decisions/0402-who-asked-from-ingress.md
- applies: core
- evidence: test
- critical: yes

spec[routing.caller.session-is-agent]
A request that carries a session's token, or comes from a process that a session's client started, MUST count as an agent's request.
- status: proposed
- source: decisions/0402-who-asked-from-ingress.md
- applies: core
- evidence: test
- critical: yes

## Grades

The owner's three questions are the three grades a person sees. A grader answers each question by choosing among described levels, and the router scales the answer to 0 to 10.

For the complexity question the owner asks to "consider other ways to assess complexity". Decision 0400 grades complexity from described levels; other measures, such as the size of the change or the number of systems it touches, remain open for the owner.

spec[routing.grade.questions]
The router MUST grade the work on three questions: whether it requires taste, whether it is a challenging software engineering problem, and whether parallel work would finish it sooner.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.grade.taste]
The taste question MUST ask whether the work involves writing, visual design, audio design, or music, or requires sophisticated high-level systems architecture design.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.grade.scale]
Each grade MUST be a number from 0 to 10.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test
- note: Owner: "perhaps we can have the grader answer on some scale from 0-10". The owner hedged the scale, so it waits on the owner.

spec[routing.grade.inspectable]
The router MUST receive each grade as a value that its rules read, not as prose.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.grade.where]
The grader MUST run on the device or on a harness in the pool, and prompt text MUST NOT be sent anywhere else for grading.
- status: proposed
- source: decisions/0912-local-models-internal.md
- applies: core
- evidence: test
- critical: yes

spec[routing.grade.deadline]
If grading fails or passes its deadline, the router MUST still start the session, using the default rule, and MUST record that grading did not finish.
- status: proposed
- source: decisions/0912-local-models-internal.md
- applies: core
- evidence: test
- note: The default rule is `routing.rule.default`.

spec[routing.grade.fuel-counted+2]
Interactive session launches MUST default to deterministic sub-millisecond zero-I/O grading with zero model calls. Metered model grading MUST run only for opted-in ambiguous background mission dispatches through a launch plan, and its fuel MUST count toward that mission's fuel.
- status: proposed
- source: decisions/0405-launch-plan-replaces-argv-patterns.md
- applies: core, trail
- evidence: test, budget

## Rules and model sets

The owner names three model sets. The rules pick a set from the grades; harness selection then picks an offer inside it.

spec[routing.sets.defaults]
Vapor MUST ship three model sets: tasteful (Fable, Opus), best (Fable, Astra, Carbon), and mid-tier (Sol, Opus, Neon).
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.rule.tasteful]
When the taste grade is at or above its threshold, the router MUST choose from the tasteful model set.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.rule.best]
When the complexity grade is at or above its threshold, the router MUST choose from the best model set.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.rule.manager+2]
The manager of a mission MUST be routed by its manager routing setting, whose model set contains only mid-tier families.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test
- note: It applies the owner's rule `manager.model.mid-tier`. The owner names "neon/sol/opus" for managers. Leaving out Antigravity, and with it Neon, until Vapor meters Antigravity launches is a limit for the owner to rule on.
- note: A manager turn runs with no terminal because of `manager.turn.no-terminal`.

spec[routing.rule.ultra]
While ultra mode is on for a session, the router MUST choose the session's model from the mid-tier model set, whatever the taste and complexity grades say.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test
- note: Owner: ultra mode "should always use mid-tier agents". This settles how `routing.rule.tasteful` and `routing.rule.best` combine with `routing.ultra.mid-tier`. Among mid-tier families, ones that are also tasteful come first when the taste grade is high.

spec[routing.rule.default]
When no other rule fires, including when a grade is unknown, the router MUST choose from the mid-tier model set.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test

spec[routing.rule.step-down]
When the chosen model set has no eligible offer, the router MAY choose from a less costly set and MUST NOT choose from a more costly one.
- status: proposed
- source: decisions/0400-router-is-grader-plus-rules.md
- applies: core
- evidence: test

## Plan notes

The router writes the plan note from a fixed template and places it in front of the first prompt on every provider.

spec[routing.plan-note.written]
When the router routes a session's work, it MUST write a plan note.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test

spec[routing.plan-note.passed]
The plan note MUST be passed as context to the chosen harness with the first prompt of the session.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey

spec[routing.plan-note.envelope+2]
Vapor MUST store the plan note as structured trail metadata rather than prepending it to interactive prompt text by default, injecting a Vapor context envelope into prompt text only on a switch or resume continuation or when requested. Whenever Vapor context is placed in a prompt, it MUST sit inside one versioned opening and closing envelope before the person's prompt so trail adapters decode it apart from the person's words.
- status: proposed
- source: decisions/0404-plan-note-in-first-prompt.md
- applies: core, trail
- evidence: test
- note: Storing the plan note out of interactive first-prompt text by default narrows `routing.plan-note.passed` so client transcripts and terminal echoes stay clean; the owner decides.

## Stored routing decisions

Each routing decision is stored in the trail, as `routing.decision.in-trail` requires, so that later data can improve routing.

spec[routing.decision.candidates]
A stored routing decision MUST hold every offer that was considered, the rule that fired, and the fallback order.
- status: proposed
- source: decisions/0403-routing-record-keeps-candidates.md
- applies: core, trail
- evidence: test

spec[routing.decision.no-prompt-text]
A stored routing decision MUST NOT hold the text of the prompt it routed.
- status: proposed
- source: decisions/0403-routing-record-keeps-candidates.md
- applies: core, trail
- evidence: test
- critical: yes

spec[routing.plan-note.default-form]
At the default content setting, a stored routing decision MUST hold its plan note only as a hash and a length.
- status: proposed
- source: decisions/0403-routing-record-keeps-candidates.md
- applies: core, trail
- evidence: test
- note: Conflict: the ruled plan note entry says plan notes are stored in the trail, and this statement keeps only a hash and a length by default. Until the owner rules on whether the trail keeps the note's text by default, the ruled entry stands and this statement stays proposed.

## Launch plans

Every launch Vapor builds, for a session, a manager turn, or the grader, comes from one launch plan, so every launch is metered the same way.

spec[routing.launch.plan]
Every launch that Vapor builds MUST come from one launch plan that names the mode, the model, the effort, the ultra mode settings, and whether the launch starts, forks, or continues a native session.
- status: proposed
- source: decisions/0405-launch-plan-replaces-argv-patterns.md
- applies: core
- evidence: test
- note: Continuing a native session is the variant that `mission.session.continues` relies on.

## Configuration

The routing configuration is its own file, shown in onboarding and editable from the interface, the CLI, and an agent.

spec[routing.config.visible]
After Add Harnesses, onboarding MUST go to Setup Routing, which shows the default routing configuration.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac
- evidence: journey
- note: With settings over scopes, the routing configuration is the routing settings of the global definition (decision 1803).

spec[routing.config.conditional-write+2]
A change to the routing settings at a scope MUST be saved only if the definition that holds them has not changed since the writer read it.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[routing.sets.earlier-file-kept+2]
Vapor MUST read each earlier routing or approvals file once to seed the global definition, and MUST NOT write it.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test
- critical: yes

## Routing settings over scopes

Routing is a set of scoped settings: a mission is a stable domain because its routing applies to every session it starts and every session moved into it.

spec[routing.scope.nearest]
Every routing setting MUST be resolved from the session, its mission, its project, and the global definition, the nearest that sets it winning.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[routing.scope.explained]
For each routing decision, Vapor MUST be able to show which scope set each setting it used.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[routing.scope.from-next-launch]
When a session's scopes change, Vapor MUST apply the new routing settings from the session's next launch decision and never to a turn in progress.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test

spec[routing.scope.spend-widening]
A change a mission makes to itself that raises a spend-bearing setting's resolved value, or sets one that was unset, MUST wait for the person.
- status: proposed
- source: decisions/1803-settings-over-seven-layers.md
- applies: core
- evidence: test
- critical: yes
