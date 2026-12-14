# The Decision and grants

Anything in Vapor that needs an answer is one record, a Decision, with named choices, an asker, a subject, and a deadline with a safe default. A Decision is offered to a mission's rules, then its program, then its manager, then the person, and only a grant lets a mission's own handlers answer it. Grants name what a mission and its sessions may make Vapor do, and they only narrow.

## The Decision

Every stage answers or passes, and an answer takes effect only while the Decision is open and at that stage.

spec[decision.one-record]
Anything in Vapor that needs an answer MUST be recorded as a Decision with named choices.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[decision.named-choices+2]
A Decision MUST name its asker, what it is about, and its deadline, MUST offer between one and eight named choices, and its deadline default MUST be a choice that can do no harm the person did not already accept. A question Decision MAY also accept a size-bounded free-text or multi-choice answer payload validated whole against control characters at admission.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[decision.handler-order]
A Decision MUST be offered to the mission's rules, then its program, then its manager model, then the person.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test, model

spec[decision.fall-through]
A stage that passes, fails, times out, or names a choice it may not choose MUST hand the Decision to the next stage, and no stage MUST answer after a later stage was reached.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test, model

spec[decision.stages.by-kind]
A Decision MUST skip the stages its kind does not allow.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[decision.person-only]
A Decision about a handoff, a self-change under ask, a change outside the self-change limits, a grant, or an approval on the fixed floor MUST be answered only by the person.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test, model
- critical: yes

spec[decision.deadline-safe]
A Decision that reaches its deadline MUST take its stated safe default or expire with no effect.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test, model

spec[decision.answer.conditional+2]
An answer to a Decision MUST take effect only if the Decision is still open and at the answering stage, and ending a mission MUST withdraw its open Decisions. A Decision about an uncertain outcome that is opened after its mission ended MUST be answered only by the person, MUST only record the outcome, and MUST NOT offer a retry.
- status: proposed
- source: decisions/1610-settle-entries-before-ending-starting-or-moving.md
- applies: core
- evidence: test, model
- critical: yes

## Approval requests as Decisions

Approvals keep every safety property of the judge: the fixed floor goes to the person, nothing but the person refuses, and a rule answers only one simple command matched word by word.

spec[decision.approval.floor]
An approval request on the fixed floor MUST go to the person, whatever any rule, program, or model says.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[decision.approval.allow-once-only]
No stage but the person MUST choose anything for an approval request other than allowing it once or leaving it to the person.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[decision.approval.no-refusal]
Vapor MUST NOT refuse an approval request on the person's behalf.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[decision.approval.error-to-person]
An approval request whose rule, judge, or answer fails MUST go to the person.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[decision.approval.verdict-only]
Under the review approvals mode, no rule MUST answer an approval request, and the judge's verdict MUST only be recorded.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test

spec[decision.approval.one-simple-command]
A rule MUST answer an approval request only when the request is exactly one simple command, matched by its parsed words.
- status: proposed
- source: decisions/1505-one-decision-record.md
- applies: core
- evidence: test
- critical: yes

spec[decision.approval.verified-surface+3]
At the person stage, an answer outside the session's terminal MUST come from a verified local or paired person choosing “allow once” or “decline”. The app MUST show the full parsed command or action with arguments and bind the answer to the Decision ID and request digest verified on reread.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android, tui, browser
- evidence: test, journey
- critical: yes
- was: decision.approval.terminal-only

spec[approval-request.policy.host-only]
Standing approval policy MUST change only on the host. Answering an individual request MUST NOT change that policy.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android, tui, browser
- evidence: test
- critical: yes

spec[approval-request.policy.scoped]
The approvals mode MUST be a scoped setting that applies to a session whoever started it, and an unattended session whose approval request reaches the person MUST wait and show that it waits on every surface.
- status: proposed
- source: decisions/1806-one-rule-for-each-limit.md
- applies: core
- evidence: test

## Grants

Grants confine what rules, programs, and managers make Vapor do, because those handlers have no other way to act. A command run inside an agent's session acts as that session; that is attribution and a checked default path, not prevention against a process that strips its environment.

spec[grant.names]
A grant MUST name command families, a record scope, and where relevant harnesses, paths, fuel, and an expiry.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: test

spec[grant.narrow-only]
The grants of a session or a program MUST be contained in its mission's grants.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test, model

spec[grant.child-missions]
The grants of a child mission MUST be contained in its parent mission's grants.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: test, model

spec[grant.effects-checked]
Vapor MUST check every effect from a rule, a program, or a manager against the mission's grants before carrying it out.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: test
- critical: yes

spec[grant.decide]
A mission's rules, program, or manager MUST answer a Decision automatically only under a grant naming that kind of Decision, and only the person MUST be able to grant it for approvals and uncertain outcomes.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: test
- critical: yes

spec[grant.acting-session]
A Vapor command run inside an agent's session MUST act as that session, and acts reserved to the person MUST be refused there.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: test
- critical: yes

spec[grant.siblings-by-grant]
A session MUST see or prompt another session of its mission only under a grant that names that.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[grant.honest]
Vapor's public text MUST say that grants confine what rules, programs, and managers make Vapor do, and that for what agents do with their session token they only label the act and limit it on the normal path.
- status: proposed
- source: decisions/1508-grants-only-narrow.md
- applies: core
- evidence: none
