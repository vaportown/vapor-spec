# Turns, activity, and summaries

A session's turn is either working or paused, and Vapor says why. While a turn works, every surface shows one activity line built by rule. When a turn ends, one short helper call summarizes it, classifies its outcome, extracts what needs the person, and keeps the session's title current. This file covers turn states, the activity line, summaries, extracted needs-you items, titles, the helper call, where derived text is stored, and the removal of local models from the settings.

## Turn states

spec[session.turn.paused-kinds]
While a turn is open, Vapor MUST tell apart a turn that is working from a turn that is paused, and MUST name why a paused turn is paused.
- status: accepted
- source: owner 2026-12-08
- applies: core, trail
- evidence: test

spec[session.turn.pause-owner-kinds]
Vapor MUST recognise a turn paused by a question, by a permission prompt, by an error, and by the person stopping it.
- status: accepted
- source: owner 2026-12-08
- applies: core, trail
- evidence: test, journey

spec[session.turn.pause-more-kinds]
Vapor MUST also recognise a turn paused for a plan approval, a sign-in, a usage limit, a mission's fuel stop, agents it started that still run, a hold by the wrapper, and a lost process.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core, trail
- evidence: test

spec[session.turn.signal-level]
Vapor MUST record with each session state the level of the signal it came from: declared by the client, recorded in its transcript, observed on its screen, or inferred from timing.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core
- evidence: test

spec[session.turn.higher-signal-wins]
When two signals disagree about a session's state, Vapor MUST use the one of the higher level, and MUST NOT let a lower-level signal end a pause that a higher-level signal opened.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core
- evidence: test

spec[session.turn.inferred-not-needs-you]
A state inferred only from timing MUST NOT make a session need you.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core
- evidence: test
- critical: yes

spec[session.turn.pause-notification+3]
When a turn pauses for something a person must answer (a question, an approval request, or a usage limit with no harness left), Vapor MUST raise a Decision for it. When a turn or browser tab pauses for an interactive step with no Decision choices, Vapor MUST open an open-only notification with no separate answer authority, and MUST resolve the Decision or notification when the pause ends.
- status: proposed
- source: decisions/1510-decision-notification-bridge-and-kernel-cutover.md
- applies: core, browser
- evidence: test, journey

spec[session.turn.hooks-through-plan]
Vapor MUST install a client's hooks only through the settings of the launch it builds, and MUST NOT change a file the person owns to install them.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core
- evidence: test
- critical: yes

spec[session.turn.state-no-text]
An event that reports a session's state MUST NOT contain text from the session.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core
- evidence: test
- critical: yes

spec[session.turn.pause-intervals]
Vapor MUST record each pause of a turn with the time it started and the time it ended.
- status: proposed
- source: decisions/0900-turn-states-from-ranked-signals.md
- applies: core, trail
- evidence: test

## Chapters

spec[summary.chapter.same-call]
When Vapor summarizes a finished turn, the same call MUST decide whether the turn opens a chapter and return the summary of its chapter so far.
- status: accepted
- source: owner 2026-12-10
- applies: core, trail
- evidence: test
- critical: yes
- note: Milestone MVP

spec[summary.chapter.context]
The turn summary call MUST receive the running summary of the preceding turns in the current chapter, when one exists.
- status: accepted
- source: owner 2026-12-10
- applies: core
- evidence: test

spec[summary.chapter.length]
A turn summary MUST stay short. A chapter summary MAY take more space to explain the work across its turns.
- status: accepted
- source: owner 2026-12-10
- applies: core, trail-ui
- evidence: test

spec[summary.chapter.boundary]
Vapor MUST group turns by the objective they advance, preserving chapter membership across a change of harness that continues the same work.
- status: proposed
- source: decisions/0913-turns-form-chapters.md
- applies: core, trail
- evidence: test

spec[summary.chapter.apply-once]
Vapor MUST apply a turn and its chapter summary together, once for each revision, against the preceding chapter revision used by the call.
- status: proposed
- source: decisions/0913-turns-form-chapters.md
- applies: core, trail
- evidence: test

spec[summary.chapter.retention]
Vapor MUST apply the turn digest's redaction, retention, deletion, and sync settings to chapter summaries, including revisions awaiting delivery.
- status: proposed
- source: decisions/0913-turns-form-chapters.md
- applies: core, trail, web
- evidence: test
- critical: yes

## Live activity

In this section, thinking text means an activity label the client displays publicly while working. Private reasoning is outside the input to an activity line. When the client provides only a working signal, show the working state.

spec[session.activity.thinking-first]
While a turn is working, a surface MUST show the newest thinking text of the turn when the client wrote any, and otherwise a summary of the newest response.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui, mac, tui, ios
- evidence: test
- note: Milestone MVP

spec[session.activity.tools-summarized]
While a turn is working, a surface MUST show a summary of the tools being called.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui, mac, tui, ios
- evidence: test
- note: Milestone MVP

spec[session.activity.standard-phrases]
Vapor MUST describe each tool call with a fixed verb and object for the call's kind, and MUST group consecutive calls of one kind into one phrase with a count.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui
- evidence: test

spec[session.activity.no-model]
Vapor MUST compute the live activity line without a model call.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui, core
- evidence: test, budget

spec[session.activity.deterministic]
The same trail events MUST yield the same activity line.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui
- evidence: test

spec[session.activity.unknown-tool]
A tool call of an unknown kind MUST be described with its native name, and a tool call through an MCP server with the server's name and the tool's name.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui
- evidence: test

spec[session.activity.no-arguments]
The activity line MUST NOT show a command's arguments, a flag's value, a URL beyond its host, or an absolute path.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui
- evidence: test
- critical: yes

spec[session.activity.redacted]
Vapor MUST remove secrets from any text it puts in the activity line.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui
- evidence: test
- critical: yes

spec[session.activity.bounded]
The activity line MUST hold at most one headline and three tool groups, and MUST say how many groups it left out.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui
- evidence: test

spec[session.activity.signal]
The activity line MUST carry the signal level of the session state it accompanies.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: trail-ui, core
- evidence: test

## Response summaries

spec[summary.mid-turn.shortened]
Vapor MUST shorten a mid-turn response to a word limit.
- status: accepted
- source: owner 2026-12-08
- applies: core, trail-ui
- evidence: test

spec[summary.mid-turn.by-rule]
Vapor MUST shorten a mid-turn response by rule, without a model call.
- status: proposed
- source: decisions/0902-mid-turn-by-rule.md
- applies: core, trail-ui
- evidence: test

spec[summary.final.shortened-classified]
Vapor MUST shorten a final response to a word limit, classify its outcome, and extract what needs you from it.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[summary.final.harness-model+2]
Vapor MUST use a harness to summarize, classify and extract a final response except for the last local backup described here. For automatic summaries, if Sonnet cannot start, Vapor MUST consider only the backups the person enabled, in order of Codex, Antigravity and local Ollama. Only that last option MAY run a local model directly on the same host. Once a call may have been sent, Vapor MUST NOT send the turn to another helper.
- status: accepted
- source: decisions/0916-local-summary-backup.md
- applies: core
- evidence: test
- critical: yes
- note: Milestone MVP

spec[summary.final.extract-kinds]
The extraction MUST find explicit questions to the person, work left undone that waits on the person, and side notes that could be followed up.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[summary.final.described-levels]
The classification MUST choose among described outcomes and described needs-you levels, and MUST NOT produce a bare numeric score.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[summary.final.quote-verified]
Vapor MUST keep an extracted item only when the quote it cites occurs in the response.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test
- critical: yes

spec[summary.final.limits-enforced]
Vapor MUST enforce the word limits of a summary and an extracted item in its own code.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[summary.final.empty-allowed]
When nothing in a final response needs the person, the extraction MUST return no item.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[summary.final.pause-no-call]
Vapor MUST NOT run the final-response call for a turn that ended in a pause.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[summary.final.fallback]
When no helper call can run, Vapor MUST still show a rule-based summary of the final response.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core, trail-ui
- evidence: test

spec[summary.eval.pass-bar]
A change to the final-response prompt, schema, or model family MUST meet the evaluation's pass bar before it ships.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test
- note: The pass bar and the evaluation set live with the evaluation. Labelled cases taken from a person's own sessions stay on that person's host.

spec[summary.eval.ci-model-free]
The digest tests that run in continuous integration MUST use synthetic cases and recorded outputs, and MUST NOT start a client.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test
- critical: yes

spec[summary.eval.person-capped]
An evaluation against a live model MUST be started by a person under a fuel cap the owner approved, and MUST NOT run in automated checks.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[summary.final.ask-line]
Vapor MUST keep for each turn a one-sentence line that restates what the person asked for in it.
- status: retired
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test
- note: Retired from the turn-digest schema in favour of the turn summary, chapter summary, and inline digest `asks` (decisions 0903 and 0913).

spec[summary.final.scrubbed]
Vapor MUST remove secrets from model-written summaries, ask lines, items, and titles before it stores them.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test
- critical: yes

spec[summary.frames-not-records]
Vapor MUST NOT store a mid-turn summary or a live activity line.
- status: proposed
- source: decisions/0901-activity-line-by-rule.md
- applies: core, trail
- evidence: test

## Needs-you items

spec[needs-you.detected.from-items]
Each item extracted from a final response MUST become a needs-you notification that names the turn and the quote it came from.
- status: retired
- source: decisions/1510-decision-notification-bridge-and-kernel-cutover.md
- applies: core
- evidence: test
- replaced-by: needs-you.detected.answer-inline
- note: Retired by decision 1510 (superseding decision 0904): extracted `asks` stay on the turn digest for inline reply without minting `notifications` rows.

spec[needs-you.detected.followup-passive]
A follow-up extracted from a side note MUST be listed with the session's open needs-you notifications and MUST NOT count toward the needs-you count or interrupt the person.
- status: retired
- source: decisions/1510-decision-notification-bridge-and-kernel-cutover.md
- applies: core, mac, ios, tui
- evidence: test
- note: Retired by decision 1510 (superseding decision 0905): side-note follow-ups stay on the turn digest rather than minting passive `notifications` rows.

spec[needs-you.detected.answer-as-prompt]
When a person answers extracted items, Vapor MUST deliver the answers to the session as one prompt.
- status: proposed
- source: decisions/0906-answers-go-as-prompts.md
- applies: core, mac, ios, tui
- evidence: test, journey

spec[needs-you.detected.answer-inline]
A person MUST be able to answer the questions extracted from a session's last turn where the session's summary is shown.
- status: accepted
- source: owner 2026-12-08
- applies: mac, trail-ui
- evidence: journey

spec[needs-you.detected.superseded]
When the person starts a new turn in a session, Vapor MUST resolve that session's open extracted questions and pending items that the turn did not answer.
- status: proposed
- source: decisions/0906-answers-go-as-prompts.md
- applies: core
- evidence: test

spec[needs-you.detected.declared-first]
When an extracted item asks what an open declared request already asks, Vapor MUST drop the extracted item.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[needs-you.detected.no-remote-interrupt]
An extracted item MUST NOT, on its own, interrupt the person on any device or wake a mission's manager.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core, ios
- evidence: test

spec[needs-you.item.answer-kind]
Each extracted item MUST carry how it is answered (one choice, several choices, free text, or approval of an action) and the options it offers when it offers any.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[needs-you.item.options-grounded]
Vapor MUST keep an extracted option only when it occurs in the response.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[needs-you.item.group]
The items extracted from one turn MUST share a group.
- status: proposed
- source: decisions/0906-answers-go-as-prompts.md
- applies: core
- evidence: test

## Titles

spec[session.title.generated+2]
Vapor MUST generate the session title as a short summary of its latest chapter.
- status: accepted
- source: owner 2026-12-12
- applies: core
- evidence: test

spec[session.title.automatic]
Vapor MUST generate session titles automatically and MUST NOT offer a way to edit them by hand.
- status: accepted
- source: owner 2026-12-12
- applies: core, mac, ios, tui
- evidence: test, journey
- critical: yes

spec[session.title.not-redundant]
A generated title MUST NOT repeat the session's project name or its newest turn summary.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[session.title.regenerated]
Vapor MUST generate a session's title again as the session goes on, and not only after its first turn.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[session.title.no-flap]
Vapor MUST NOT change a session's title back to a title it replaced within its last three title changes.
- status: retired
- source: decisions/0907-title-from-turn-summaries.md
- applies: core
- evidence: none
- replaced-by: session.title.automatic

spec[session.title.person-wins]
Vapor MUST NOT replace a title the person set.
- status: retired
- source: decisions/0907-title-from-turn-summaries.md
- applies: core
- evidence: none
- replaced-by: session.title.automatic

spec[session.summary.generated+2]
Vapor MUST display the current chapter summary above the latest turn summary when both are available.
- status: accepted
- source: owner 2026-12-12
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- critical: yes
- note: Milestone MVP

spec[session.summary.no-flap]
Vapor MUST NOT change a session summary back to one it replaced within its last three changes.
- status: retired
- source: decisions/0907-title-from-turn-summaries.md
- applies: core
- evidence: none
- replaced-by: summary.chapter.latest

spec[summary.chapter.title-pair]
When a chapter opens, Vapor MUST generate a title and longer summary for it and finalize the preceding chapter's title and summary when there is one.
- status: accepted
- source: owner 2026-12-12
- applies: core
- evidence: test
- note: Milestone MVP

spec[summary.chapter.latest]
Vapor MUST keep only the latest title and summary for each chapter, preserving the final pair when the chapter closes.
- status: accepted
- source: owner 2026-12-12
- applies: core
- evidence: test
- note: Milestone MVP

spec[summary.chapter.boundary-commit]
Vapor MUST apply both sides of a chapter boundary together against the same validated revisions. A stale result MUST NOT replace a newer one.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: core
- evidence: test

spec[summary.pending.original]
While a summary is pending, the surface MUST keep the permitted original readable and indicate progress with a subtle shimmer when motion is supported and enabled.
- status: accepted
- source: owner 2026-12-12
- applies: mac, ios, tui, trail-ui
- evidence: test, journey
- note: Milestone MVP

spec[summary.pending.accessible]
A summary transition MUST preserve focus, announce one result, and avoid intermediate words. Reduced motion and static surfaces MUST use a stationary status.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: ui, mac, ios, tui, trail-ui
- evidence: test, journey

spec[session.title.fallback-scrubbed]
Before storing or syncing any provisional terminal-escape title or first-prompt fallback title while a chapter title is pending or unavailable, Vapor MUST strip control sequences and client prefixes, enforce length bounds, and scrub secrets.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: core, trail
- evidence: test
- critical: yes

spec[session.grid.activity]
The session grid MUST show the latest turn summary and a separate deterministic activity line for work in progress.
- status: accepted
- source: owner 2026-12-12
- applies: ui, mac, ios, tui
- evidence: test, journey
- critical: yes
- note: Milestone MVP

spec[digest.backfill.bounded]
Vapor MUST summarize sessions that ended before it began summarizing only within a daily fuel cap, and only while no live session waits for a summary.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core
- evidence: test, budget

spec[digest.backfill.no-items]
Vapor MUST NOT open a needs-you notification from a session summarized after it ended.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core
- evidence: test

## The helper call

spec[helper.not-a-session+3]
Vapor MUST run derived-text and other helper calls headlessly in isolated directories without opening a Rex pane or requiring manual summary-grant setup when derived text is enabled. Helper calls MUST stay out of the person's session list, search results, and usage comparisons by default, recording only an inspectable derived receipt for system-mission calls and never creating a session, trail, or retained transcript.
- status: proposed
- source: decisions/0914-system-missions-for-derived-work.md
- applies: core, trail
- evidence: test
- critical: yes

spec[helper.no-tools+3]
Vapor MUST run a helper call only on a qualified tool-free light-tier launch through Claude (Sonnet), Codex (Terra with web search and MCP servers disabled), Antigravity (Hydrogen) or the local Ollama backup allowed by summary.final.harness-model. Vapor MUST abort on a tool or MCP event, enforce the session's vendor restriction and skip any exclusive-slot harness during a slot switch. The local backup MUST connect only over loopback and MUST NOT launch OpenCode or use OpenRouter.
- status: proposed
- source: decisions/0916-local-summary-backup.md
- applies: core
- evidence: test
- critical: yes

spec[helper.small-tier+2]
A helper call for summaries or titles MUST use a model from the small-tier model set. Only for the last automatic summary backup, this set MAY include verified local Ollama weights of at most eight billion parameters already installed on the host. Vapor MUST reject an unknown size, remote inference or insufficient context.
- status: accepted
- source: decisions/0916-local-summary-backup.md
- applies: core
- evidence: test

spec[helper.metered]
Vapor MUST measure the fuel of every helper call and MUST report it apart from the fuel of the session it served.
- status: proposed
- source: decisions/0909-helper-metered-from-result.md
- applies: core, trail
- evidence: test

spec[helper.overhead]
Vapor MUST record a helper call's fuel as overhead of the session or mission it served, and MUST NOT count it in that session's fuel, in any turn's fuel, in any bar, or in any comparison between sessions.
- status: proposed
- source: decisions/1013-overhead-outside-session-fuel.md
- applies: core, trail
- evidence: test

spec[helper.tiers]
A helper call MUST name its tier, and every tier MUST run with no tools.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.call-cap]
A helper call MUST carry a fuel cap, and Vapor MUST NOT start a call whose estimated cost passes it.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.deadline]
Vapor MUST stop a helper call at its deadline and report the timeout to the caller.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.typed-failure]
A helper call MUST end with a result or with one of a fixed set of failures that the caller can tell apart.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.leased+2]
A helper call through a harness MUST hold a lease on that harness while it runs. The local Ollama backup MUST verify permission and reserve the turn before inference.
- status: proposed
- source: decisions/0916-local-summary-backup.md
- applies: core
- evidence: test, model

spec[helper.headroom]
Vapor MUST NOT run a helper call on a provider login that is near its usage limit.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.one-per-turn]
Vapor MUST make at most one helper call for each finished turn, and MUST NOT make one for a mid-turn response.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test, budget

spec[helper.cached]
Vapor MUST reuse a helper result for the same purpose and the same input instead of calling again.
- status: proposed
- source: decisions/0903-final-digest-one-call.md
- applies: core
- evidence: test

spec[helper.no-step-up]
When no harness can run a helper call within its limits, Vapor MUST wait or fall back, and MUST NOT use a costlier model set.
- status: proposed
- source: decisions/0910-helper-is-not-a-session.md
- applies: core
- evidence: test

spec[helper.redacted]
Vapor MUST remove secrets from session text before a helper call sends it.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core
- evidence: test
- critical: yes

spec[helper.vendor-setting]
The person MUST be able to keep session text from reaching any vendor other than the session's own.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core
- evidence: test
- critical: yes

## Digest storage

spec[digest.stored-apart]
Vapor MUST store turn summaries, ask lines, extracted items, generated titles, session summaries, and error signatures in one store of its own, apart from the trail index and from facts.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: trail, core
- evidence: test

spec[digest.quote-by-reference]
Vapor MUST store an extracted item's quote as a reference into the session's content, not as text.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: trail
- evidence: test

spec[digest.off]
When the person turns derived text off, Vapor MUST make no helper call for summaries or titles, MUST delete the stored summaries, ask lines, items, generated titles, and error signatures, and MUST store no new ones.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core, trail
- evidence: test
- critical: yes

spec[digest.off.everywhere]
Turning derived text off MUST apply to every device of the person and to the relay, which MUST delete their derived text, and a device that was offline MUST apply it before it shows any derived text.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core, trail
- evidence: test
- critical: yes

spec[digest.forget]
Deleting a trail's content MUST also delete its summaries, extracted items, and generated titles.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: trail, core
- evidence: test

spec[digest.sealed+2]
Summary, ask line, item, and title text persisted through sync MUST leave the host only sealed end to end for the person's device group, regardless of whether trail content relay is turned on; trail content relay MAY stream session content over transient device-to-device TLS connections and MUST NOT store unsealed digest text in relay sync tables.
- status: proposed
- source: decisions/1404-end-to-end-sealed-personal-sync.md
- applies: core, web
- evidence: test
- critical: yes

spec[digest.revision]
Each stored digest MUST carry a revision that rises each time it is remade.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core, trail
- evidence: test

spec[digest.session-summary-event]
Vapor MUST emit an event without text each time it applies a new session summary.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: core
- evidence: test

## Local models

spec[settings.local-models.hidden]
Vapor's settings MUST NOT list local models.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test

spec[settings.local-models.dictation-kept]
Dictation MUST keep working after local models leave the settings.
- status: proposed
- source: decisions/0912-local-models-internal.md
- applies: mac, ios
- evidence: journey

spec[settings.local-models.helper-kept]
Removing local models from the settings MUST keep the app's model helper process and its socket running.
- status: retired
- source: decisions/0912-local-models-internal.md
- applies: mac
- evidence: none
- note: Retired: dictation and local embeddings use on-demand workers with an idle timeout rather than an always-running `ml.sock` helper process (decision 0912).

## Mission summaries

A mission can show the latest turn before its longer report changes.

spec[summary.mission.facts+2]
When a turn ends, Vapor MUST update the mission’s counts and states immediately and show the latest available turn summary. Only the aggregate narrative MAY wait for the mission’s summary schedule.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: core
- evidence: test
