# vapor-trail-ui

vapor-trail-ui renders sessions from trails: a timeline of turns and items for reading a session, and a session summary for rows, headers, and the menu bar. It holds no session content of its own and reads it only through the trail.

## Sessions rendered from trails

spec[session.timeline.from-trail]
vapor-trail-ui MUST build each timeline from the session's trail.
- status: accepted
- source: owner 2026-12-07
- applies: trail-ui, core
- evidence: test
- note: Owner: "create vapor-trail-ui, which is based on trail, our generic way to think about agent sessions."
- note: An open request is the one thing a timeline shows that does not come from the trail: `session.request.from-notification`.

spec[session.timeline.one-across-harnesses]
A session that ran on more than one harness MUST render as one timeline.
- status: accepted
- source: owner 2026-12-07
- applies: trail-ui, tui, mac, ios
- evidence: test, journey
- note: Owner: "these sessions can switch between harnesses."
- note: Milestone MVP

spec[session.switch.shown]
When a session switches harness, its timeline MUST show the switch with both harnesses and the reason.
- status: proposed
- source: decisions/0604-timeline-is-a-projection.md
- applies: trail-ui, tui, mac, ios
- evidence: test, journey

spec[session.routing.shown]
A timeline MUST show each routing decision at the point where it applied, and MUST show its plan note when the trail holds the note's text.
- status: proposed
- source: decisions/0604-timeline-is-a-projection.md
- applies: trail-ui, tui, mac, ios
- evidence: test

spec[session.turn.fold+4]
The session reader MUST open on chapter and turn summaries with detailed statistics folded. Expanding a turn MUST reveal its permitted prompt, Markdown response, attachments, and folded steps, or explain why the original is unavailable.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: trail-ui, tui, mac, ios
- evidence: test, journey
- note: Shows an explicit unavailable state when the device is offline, trail content relay is off, or a by-reference file is gone.

spec[session.timeline.chapter-reader]
The session reader MUST show previous chapter summaries, the current chapter summary, and the latest turn summary. A person MUST be able to expand a chapter to read its turn summaries.
- status: accepted
- source: owner 2026-12-10
- applies: trail-ui, mac, ios, tui
- evidence: journey
- critical: yes
- note: Milestone MVP

spec[session.timeline.original]
On a desktop with a reachable Rex pane, the session reader MUST offer to open the original session there.
- status: accepted
- source: owner 2026-12-10
- applies: trail-ui, mac, tui
- evidence: journey

spec[session.context.not-prompt]
A surface MUST draw Vapor context apart from the person's prompt and MUST NOT draw it as the person's prompt.
- status: proposed
- source: decisions/0604-timeline-is-a-projection.md
- applies: trail-ui, tui, mac, ios
- evidence: test

spec[session.link.opens-place+2]
A session or lane link MUST open that place. A turn or item link MUST open its turn summary when the reader has one.
- status: proposed
- source: decisions/0913-turns-form-chapters.md
- applies: trail-ui, tui, mac, ios, forum
- evidence: journey

spec[session.timeline.cursor-reset]
When a timeline cursor comes from another version of the timeline builder or of the trail's decoding, Vapor MUST answer with a reset and MUST NOT answer from another position.
- status: proposed
- source: decisions/0604-timeline-is-a-projection.md
- applies: core, trail-ui
- evidence: test

## Newer and unknown records

An installed daemon can be newer or older than a surface, and clients add record types without notice. Nothing is dropped and nothing unknown is parsed.

spec[session.item.fallback]
Every item MUST carry a label and optional text that a surface draws when it does not know the item's kind.
- status: proposed
- source: decisions/0605-items-carry-a-fallback.md
- applies: trail-ui, core, tui, mac, ios
- evidence: test

spec[session.unknown.kept]
A native record that an adapter could not decode MUST appear as an unknown item that names its native type.
- status: proposed
- source: decisions/0605-items-carry-a-fallback.md
- applies: trail-ui, core
- evidence: test

spec[session.summary.one]
Every surface MUST draw a session's row, cell, and status from the one session summary.
- status: proposed
- source: decisions/0608-one-session-summary-and-row.md
- applies: trail-ui, core, tui, mac, ios
- evidence: test

spec[session.detail.timeline]
The Mac app's session panel MUST show the session's timeline, live while it is visible.
- status: proposed
- source: decisions/1100-session-cell.md
- applies: mac, trail-ui
- evidence: journey

spec[session.summary.older-daemon]
When a daemon does not serve session summaries, a surface MUST still draw each session row from the session record it has.
- status: proposed
- source: decisions/0608-one-session-summary-and-row.md
- applies: trail-ui, tui, mac, ios
- evidence: test

## Content and privacy

Content comes from the client's own files, or from the copy the person chose to keep, through the trail's reads.

spec[session.content.through-trail]
vapor-trail-ui MUST obtain session content only through the trail's reads.
- status: proposed
- source: decisions/0606-content-through-trail-reads.md
- applies: trail-ui, core, tui, mac, ios
- evidence: test
- critical: yes
- note: vapor-trail-ui never opens a client's file or a path named inside a trail event.

spec[session.timeline.not-stored]
Vapor MUST NOT write session content to disk in order to render a session.
- status: proposed
- source: decisions/0606-content-through-trail-reads.md
- applies: core, trail-ui, mac, ios, tui
- evidence: test
- critical: yes

spec[session.content.gone]
When the trail reports that a session's content is gone, each item MUST stay in the timeline with its kind, time, and fuel, and MUST say that its content is gone.
- status: proposed
- source: decisions/0606-content-through-trail-reads.md
- applies: trail-ui, tui, mac, ios
- evidence: test

spec[session.content.relay-opt-in]
Session content from a trail, a timeline, or a turn's steps MUST NOT leave the host unless the person has turned on trail content relay.
- status: proposed
- source: decisions/0606-content-through-trail-reads.md
- applies: core, trail, trail-ui, web, ios
- evidence: test
- critical: yes
- note: One statement for the trail's reads and the timeline's reads. The relayed form of the session list is defined with the v2 wire names.

spec[session.summary.relay-form]
A session summary that leaves the host MUST omit excerpts, the text of requests, and paths.
- status: proposed
- source: decisions/0606-content-through-trail-reads.md
- applies: core, ios
- evidence: test
- critical: yes

spec[session.attachment.verified]
A surface MUST draw an attachment as an image only when Vapor has verified its bytes as an allowed image type.
- status: proposed
- source: decisions/0603-agent-output-is-untrusted.md
- applies: trail-ui, tui, mac, ios
- evidence: test
- critical: yes

## Requests that need you

An open request is a needs-you notification. A surface answers it through the notification's answer path.

spec[session.request.from-notification]
An open request in a timeline or a session summary MUST come from a needs-you notification, and MUST NOT be derived from trail events.
- status: proposed
- source: decisions/0607-requests-come-from-notifications.md
- applies: trail-ui, core
- evidence: test
- critical: yes

spec[session.request.changed-disables]
When a needs-you notification changes while a surface shows it, the surface MUST disable its answer controls until it shows the new content.
- status: proposed
- source: decisions/0607-requests-come-from-notifications.md
- applies: trail-ui, tui, mac, ios
- evidence: test
- critical: yes

spec[session.request.reading-pause]
When an open request would approve running a command, a surface MUST NOT accept an answer until a reading pause has passed since the request was drawn.
- status: proposed
- source: decisions/0607-requests-come-from-notifications.md
- applies: trail-ui, tui, mac, ios
- evidence: test
- critical: yes

spec[session.state.unknown]
When Vapor cannot tell a session's state, a surface MUST show the session as working and MUST NOT show it as needs you.
- status: proposed
- source: decisions/0607-requests-come-from-notifications.md
- applies: trail-ui, tui, mac, ios
- evidence: test

## The Mac app, the menu bar, and fuel

spec[session.surfaces.every-app]
Every Vapor app surface MUST render summaries and statuses of agent sessions with vapor-trail-ui.
- status: accepted
- source: owner 2026-12-07
- applies: trail-ui, mac, ios, tui, browser
- evidence: test
- note: Owner: "trail ui is how vapor app uis render rich agent chat summaries, statuses, and future uis."

spec[session.surfaces.shared-components]
The Mac app and the menu bar MUST render sessions with vapor-trail-ui components.
- status: accepted
- source: owner 2026-12-07
- applies: mac, trail-ui
- evidence: test, journey
- note: Owner: "use vapor-trail-ui to flesh out how the mac app + menu bar surfaces render sessions."

spec[fuel.session.shown]
Every surface that shows a session MUST show the session's fuel.
- status: accepted
- source: owner 2026-12-07
- applies: trail-ui, tui, mac, ios
- evidence: test, journey
- note: Owner: "fuel is exposed directly in the vapor ui, and cli." The CLI's fuel statements sit with the trail's.

spec[fuel.coverage.marked]
When Vapor could not price part of a session, a surface MUST mark the session's fuel as partial.
- status: proposed
- source: decisions/0608-one-session-summary-and-row.md
- applies: trail-ui, tui, mac, ios
- evidence: test

## Retired session widgets

spec[widget.session.kinds]
A Field view MUST be able to hold a widget for a session's timeline, summary, open requests, changes, and fuel.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0609-session-widgets.md
- applies: trail-ui, ui, mac
- evidence: test, journey
- note: Decision 0513 retires these widgets alongside `field.session.dig`.

spec[widget.session.resize-budget]
While a person resizes a widget that shows a timeline, each frame MUST stay inside the frame budget.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0609-session-widgets.md
- applies: mac, trail-ui, ui
- evidence: budget
- note: The owner's statement about smooth resizing is `field.edit.smooth`. Holding the timeline widget to its own frame budget is a design choice.
