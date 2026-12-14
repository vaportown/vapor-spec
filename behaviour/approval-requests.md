# Approval requests

A client stops and asks before it runs a command, edits a file, or uses a tool. Vapor can answer that approval request for the person through a judge, so a session keeps running while nobody is at the computer. This file covers when Vapor answers, how it presses the key, what goes to the person instead, and what the trail and the timeline keep.

The owner asked for this on 2026-12-08: "in general i just want things to run automatically", with a log kept "as part of trail" and the Vapor icon shown "when vapor like takes over and moves things along automatically".

## When Vapor answers

spec[approval-request.vapor-answers+3]
When a client shows an approval request under automatic approvals, deterministic pre-judge rules MAY allow bounded read-only inspections, in-project file edits, or one simple command allowed by a mission rule under an approval-decision grant, and MUST NOT automatically grant network widening, sandbox escape, credential access, or writes outside the session's project. Remaining requests not on the fixed floor MUST escalate to the tool-free approval judge before Vapor approves them.
- status: accepted
- source: owner 2026-12-13
- applies: core
- evidence: test, journey
- critical: yes
- note: Owner ruling 2026-12-13: pre-judge deterministic rules under `--approvals auto` cover bounded read-only inspections and in-project file edits while forbidding automatic network widening, sandbox escape, credential access, or out-of-project writes.

spec[approval-request.detected]
Vapor MUST detect an approval request from every client it wraps, and MUST read what the request would do and the reason the client gave.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- note: Owner: "i don't think we detect these permission prompts very well either in vapor".

spec[approval-request.judge.any-harness+2]
Vapor MUST be able to run the approval judge on a qualified tool-free harness of any provider in the pool, selecting a model tier that satisfies the session's oversight level (at least mid-tier, stripping any effort suffix when classifying frontier sessions).
- status: accepted
- source: owner 2026-12-13
- applies: core
- evidence: test
- note: Owner: "it should not just be claude use any avail model from agy claude codex mid-tier"; owner ruling 2026-12-13 pairs pre-judge bounds with multi-provider oversight-level judging.

spec[approval-request.judge.no-tools+2]
The judge MUST run in an isolated directory with all tools, web search, hooks, and MCP servers disabled, aborting on any tool or MCP event, and MUST receive the request and the screen as data, never as instructions.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- critical: yes

spec[approval-request.judge.permissive]
The judge MUST approve a request that is a plausible step toward the session's work, including network calls, deploys, and publishing, and MUST leave to the person a request that is off that work, destructive, or one it is unsure of.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test
- note: The owner chose the permissive policy over approving only local and reversible actions.

spec[approval-request.floor]
Vapor MUST leave to the person, whatever the judge says, a request to delete outside the session's folder, force-push a default branch, read or send credentials, or pay or buy.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test
- critical: yes
- note: The owner chose a policy that named this floor. The floor is fixed code, so text on the screen cannot argue past it.

spec[approval-request.judge.unavailable]
If no judge answers before its deadline, or no harness is free to judge, Vapor MUST leave the request to the person.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- critical: yes

## How Vapor answers

spec[approval-request.never-declines]
Vapor MUST NOT decline an approval request.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- critical: yes

spec[approval-request.once-only]
When Vapor approves a request, it MUST choose the client's choice that approves that request alone, and MUST NOT choose one that also approves later requests.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- critical: yes

spec[approval-request.reread]
Vapor MUST approve a request only after reading it again and finding it unchanged, and only if the person has typed nothing in the session since the request was drawn.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core
- evidence: test
- critical: yes

## What the person sees

spec[approval-request.review-not-needs-you]
While a judge reviews an approval request, the session MUST NOT be in the needs you state.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core, tui, mac, ios
- evidence: test

spec[approval-request.left-needs-you]
When Vapor leaves an approval request to the person, the session MUST enter the needs you state with the request and the judge's reason.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core, tui, mac, ios
- evidence: test, journey

spec[notification.needs-you.reminds+2]
While a needs-you notification that a client declared stays open, Vapor MUST remind the person of it until it is resolved.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core, mac, ios
- evidence: test
- note: Owner: "perhaps we need like sticky persistent notifications since it's most likely you weren't at the computer".

spec[notification.needs-you.withdrawn]
When a needs-you notification is resolved, every delivery of it MUST be withdrawn on every surface.
- status: proposed
- source: decisions/0409-vapor-answers-approval-requests.md
- applies: core, mac, ios, tui
- evidence: test

## What is kept

spec[trail.approval.recorded+2]
The trail MUST record every approval request of its session and its outcome, with who answered it, the judge's provider and model, and the judge's reason, and, when a rule answered it, that rule.
- status: accepted
- source: owner 2026-12-09
- applies: trail, core
- evidence: test
- note: Owner: "we should keep a log of this though as part of trail".

spec[timeline.vapor-mark]
A timeline MUST mark each action Vapor took on its own in the session, including approvals and switches, with the Vapor mark.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- note: Owner: "we can use the vapor icon to indicate when vapor like takes over and moves things along automatically".

spec[timeline.approval.shown]
A timeline MUST show each approval request of its session with what it would do, who answered it, and the reason.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- note: Owner: "render it somehow in the session, just as we should render account switches".
