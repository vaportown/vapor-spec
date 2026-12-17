# Vapor launch requirements

The [MVP milestone](../MVP.md) lists the clients and the checks for each experience. The same milestone also includes rules in the existing behaviour files. Search for the exact note `Milestone MVP` across the index.

## Launch clients

spec[platform.launch.mvp]
The MVP MUST include the Mac app and its menu bar widget, the iOS app, and the terminal UI on macOS, Windows, and Linux.
- status: accepted
- source: owner 2026-12-16
- applies: mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[ui.terminal.parity]
The terminal UI MUST offer every screen and feature of the Mac app on each launch operating system.
- status: accepted
- source: owner 2026-12-16
- applies: mac, tui
- evidence: test, journey
- note: Milestone MVP

spec[ui.terminal.responsive]
The terminal UI MUST use a shared responsive layout that follows the menu bar at compact sizes and the Mac window at wide sizes. Wide layouts MUST show the session grid with selected detail on the right.
- status: accepted
- source: owner 2026-12-16
- applies: ui, tui
- evidence: test, journey
- note: Milestone MVP

spec[ui.stats.compact]
Across the window, menu bar, phone, and terminal, Vapor MUST keep metadata compact with named icons, short labels, and visual comparisons such as gauges, bars, or sparklines.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

## Conversation and history

spec[session.live.freshness]
While a session runs, Vapor MUST reflect new public activity and state changes as they arrive, independently of turn and chapter summaries.
- status: accepted
- source: owner 2026-12-16
- applies: core, trail-ui, mac, ios, tui
- evidence: test, journey, budget
- critical: yes
- note: Milestone MVP

spec[summary.turn.automatic]
With summaries enabled and permitted, Vapor MUST automatically summarize each completed turn and update its chapter without requiring a separate request for that turn.
- status: accepted
- source: owner 2026-12-16
- applies: core, trail
- evidence: test, journey
- critical: yes
- note: Milestone MVP

spec[session.timeline.live-history]
A session MUST show live status alongside its latest turn and current chapter summaries and keep earlier chapters readable as work continues.
- status: accepted
- source: owner 2026-12-16
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- critical: yes
- note: Milestone MVP

spec[session.timeline.composer]
The session MUST place the prompt input at the bottom of the conversation, below the summaries and live status. The conversation MUST keep secondary metadata out of the reading path.
- status: accepted
- source: owner 2026-12-16
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[summary.reader.disclosure]
Each client MUST distinguish a summary from its original and let the person expand and collapse it in place, including for long session and mission replies.
- status: accepted
- source: owner 2026-12-16
- applies: trail-ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[summary.media.extract]
Vapor MUST extract attachments from the original harness output, including images, video, and diagrams, even when the harness displays a placeholder.
- status: accepted
- source: owner 2026-12-16
- applies: core, trail
- evidence: test
- note: Milestone MVP

spec[summary.media.context]
The summarizer MUST receive enough permitted attachment context to relate each attachment to the result. Clients MUST display the media outside the summary with a label or description explaining that relationship.
- status: accepted
- source: owner 2026-12-16
- applies: core, trail, trail-ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[summary.media.render]
The Mac app MUST render every media and attachment type emitted by supported harnesses. The terminal UI MUST use Kitty graphics where supported and keep the attachment accessible elsewhere.
- status: accepted
- source: owner 2026-12-16
- applies: trail-ui, mac, tui
- evidence: test, journey
- note: Milestone MVP

## Missions

spec[mission.reader.latest]
A mission MUST show its latest state and outcome compactly, with its schedule and a visual fuel indicator. The person MUST be able to understand routine work without reading its full configuration.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[summary.mission.replies]
Vapor MUST use the shared summary reader for mission replies and automatically summarize long results when permitted and enabled. Clients MUST keep the full text folded until the person opens it.
- status: accepted
- source: owner 2026-12-16
- applies: core, trail-ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[mission.reader.composer]
The mission view MUST always offer a bottom prompt like the session view. It MUST make chat the primary way to change settings such as schedule and fuel.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

## The shared panel

spec[field.panel.above-title]
At every width, the shared panel MUST sit above the selected session or mission title, with tabs across the top of the panel.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[field.panel.height]
The person MUST be able to resize the panel vertically and expand or collapse it with a compact up or down chevron in the panel footer.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.panel.built-ins+2]
The panel MUST offer Forum, Browser, Music, Links, Notes, and Files as built-in apps for sessions and missions.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.panel.discovery]
When the person chooses an app for a new tab, the panel MUST list apps with icons and names. The list MUST explain that an agent can create an app and link to public documentation.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.panel.custom]
A person MUST be able to ask an agent to create a custom app and use it as a pinned tab.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.panel.vocabulary]
Vapor MUST keep the Field storage model out of everyday navigation and introduce apps in the panel. Public documentation MUST explain both concepts.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui, web
- evidence: test
- note: Milestone MVP

## Forum

spec[forum.page.rich]
An agent MUST be able to author a Forum page as a temporary interactive view with formatted text, media, diagrams, and links to related material.
- status: accepted
- source: owner 2026-12-16
- applies: core, forum, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[forum.page.diagrams]
Agents MUST be able to create and embed diagrams using Vapor’s diagram styles, including whiteboard sketches, in Forum pages.
- status: accepted
- source: owner 2026-12-16
- applies: forum, ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[forum.page.search]
People and agents MUST be able to browse Forum and find and open posts by text or meaning.
- status: accepted
- source: owner 2026-12-16
- applies: core, forum, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

## Browser and Music

spec[view.browser.pin]
When an agent opens Vapor Browser, Vapor MUST pin that browser view in the originating session or mission panel.
- status: accepted
- source: owner 2026-12-16
- applies: browser, core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[view.browser.embedded]
The Mac and iOS apps MUST use the same WebRTC path to display and control an embedded Vapor Browser tab, including on the host Mac.
- status: accepted
- source: owner 2026-12-16
- applies: browser, core, mac, ios
- evidence: test, journey
- note: Milestone MVP

spec[view.browser.expand]
The person MUST be able to expand and interact with the embedded view. A Mac panel button MUST open the same target in the full Vapor Browser app.
- status: accepted
- source: owner 2026-12-16
- applies: browser, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.music.project]
A person MUST be able to keep generated music and use it in the panel, the Vapor Music desktop app, and the web player, independently or together.
- status: accepted
- source: owner 2026-12-16
- applies: music, core, mac, ios, tui, web
- evidence: test, journey
- note: Milestone MVP

## Meeting transcripts in Notes

spec[app.notes.transcribe]
A person MUST be able to start transcribing a long meeting from the Mac menu bar prompt, the Mac window, or the iOS app.
- status: accepted
- source: owner 2026-12-16
- applies: mac, ios, tui
- evidence: test, journey
- note: Milestone MVP
- note: Terminal support follows ui.terminal.parity.

spec[app.notes.save]
Vapor MUST let the person save the meeting transcript in Notes with metadata that identifies the meeting.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[app.notes.open]
When the person saves a meeting transcript, Vapor MUST open the saved note in a session’s Notes tab.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

## Links and Files

spec[library.reader.markdown]
Links MUST keep saved articles and PDFs as structured Field records with readable Markdown and source metadata.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[library.reader.chip]
Vapor MUST show a reading link as a compact chip with available title and source metadata.
- status: accepted
- source: owner 2026-12-16
- applies: core, ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[library.reader.open]
Selecting an article or PDF chip in a session or mission, or a saved reference in Forum, MUST open the reader in a panel tab. The reader MUST offer a way back to all accessible links.
- status: accepted
- source: owner 2026-12-16
- applies: ui, forum, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[library.reader.search]
Links MUST support filtering, text search, and semantic search across saved reading material.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[library.reader.summary]
When summaries are enabled and permitted, Vapor MUST summarize saved reading material and let the person ask an agent to edit the saved Markdown to include the summary.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[library.agent.save]
An agent MUST be able to save a link explicitly, open it in the panel, and cite it in Forum. Vapor MUST instruct agents to save material intended for the person to read.
- status: accepted
- source: owner 2026-12-16
- applies: core, forum
- evidence: test, journey
- note: Milestone MVP

spec[files.preview.panel]
A session or mission MUST show file references as chips with name and type. Opening one MUST show its read-only preview in the Files tab.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui, trail-ui
- evidence: test, journey
- note: Milestone MVP

spec[files.preview.directory]
Files MUST let the person browse permitted directories and preview media and documents from connected hosts, including from iOS.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

## Keyboard and touch navigation

spec[ui.focus.prompt]
A person MUST be able to leave the prompt without sending or losing the draft and immediately use the arrow keys to browse visible sessions. Returning to the prompt MUST restore the draft for its original destination.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[ui.focus.navigation]
Grids, lists, and selectors MUST let a person move the visible selection with the arrow keys along the displayed axes. Only the active control may handle a given navigation key. Moving through choices MUST NOT submit a prompt.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[ui.focus.touch]
On mobile, a person MUST be able to leave the editor, browse the same choices, and open a result by touch without a hardware keyboard or hover.
- status: accepted
- source: owner 2026-12-16
- applies: ui, ios
- evidence: test, journey
- note: Milestone MVP

## Settings controlled by the operating system

spec[ui.settings.current]
When Vapor displays a system permission or registration, it MUST check the current system state on opening the view, on return from system settings, and after a request. An older reply MUST NOT override a more recent check. The display MUST distinguish system access from a saved preference or service registration.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios
- evidence: test, journey
- note: Milestone MVP

spec[ui.settings.confirm]
While a system change is pending, Vapor MUST identify the pending choice and prevent duplicate requests. On completion it MUST show the confirmed state or explain beside the control what still needs approval, failed, or could not be checked. Refreshing the display MUST NOT change a setting or ask for permission.
- status: accepted
- source: owner 2026-12-16
- applies: ui, mac, ios
- evidence: test, journey
- note: Milestone MVP

## Proposed interaction details

spec[ui.terminal.reflow]
Resizing across a layout threshold MUST preserve the selected conversation, draft, focus, tab, and reading position. The same layout calculation MUST govern drawing and pointer actions.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: ui, tui
- evidence: test, journey

spec[summary.reader.recovery]
A client MUST distinguish pending, unavailable, and disabled summaries from generated text. A late result MUST NOT replace newer text, cross conversations, or restore forgotten material.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: core, trail-ui, mac, ios, tui
- evidence: test, journey

spec[mission.reader.target]
A mission prompt MUST identify the mission as its target until the person selects a session. Asking about the mission MUST NOT wake it or send text to a child session.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: core, mac, ios, tui
- evidence: test, journey

spec[field.panel.isolation]
An agent MUST use a separate mission grant to change mission tabs. A session pin MUST NOT grant access to another session, its mission, or any tab content.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: core
- evidence: test
- critical: yes

spec[app.music.handoff]
Music MUST keep selected takes as versioned local projects and share a score with the web player only at the person’s request. Importing a changed score MUST preserve the original take.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: music, core, web
- evidence: test, journey
