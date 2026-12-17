# The Vapor app

The main window shows sessions and missions in a grid. Open a cell to read and reply on the right. A shared panel above the title holds tabs for the selected conversation. The menu bar shows summaries and lets you answer requests in place. See the [launch milestone](../MVP.md) for compact layouts and recovery cases.

## The grid

spec[session.grid.layout]
The Vapor app's main window MUST show sessions as a grid of cells.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test, journey
- note: Milestone MVP

spec[session.grid.cell-content+3]
A session cell MUST show its state, automatic title, and latest permitted turn summary when available. It MUST show live activity on a separate line. If the title is unavailable, the cell MAY show a fallback label. The cell MUST also show the project, model, and fuel when available. Only these three details MAY move to the reader when space is limited on Mac.
- status: proposed
- source: decisions/1115-finding-an-open-session.md
- applies: mac, ios, tui, ui
- evidence: test

spec[session.grid.stable-order]
A change of a session's state MUST NOT move its cell, except that a session whose native session ended moves to the finished sessions.
- status: proposed
- source: decisions/1101-grid-stable-order.md
- applies: mac, ios
- evidence: test

spec[session.grid.reorder]
A person MUST be able to reorder session cells by drag and drop.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test, journey

spec[session.grid.reorder-keyboard]
Every reorder a person can make by dragging MUST also be possible from the keyboard and from a menu.
- status: proposed
- source: decisions/1101-grid-stable-order.md
- applies: mac, ios, tui
- evidence: test

spec[session.grid.pin]
A person MUST be able to pin a session, and pinned sessions MUST come before other sessions.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios, tui
- evidence: test

spec[session.grid.context-menu+2]
A session cell's context menu MUST offer Open in Rex and the appropriate archive action. It MUST NOT offer to rename a session.
- status: accepted
- source: owner 2026-12-12
- applies: mac
- evidence: test, journey

spec[session.archive.reversible+2]
Archiving a session MUST keep its record and history. Unarchiving MUST restore the session to its place in the grid.
- status: proposed
- source: decisions/1113-stop-before-archive.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[session.archive.stop-before-close]
An Archive request for a working session MUST leave it visible and offer Stop or Stop and Archive. After the person chooses to stop, Vapor MUST wait for the owning host to confirm that work has stopped before closing its Rex pane.
- status: accepted
- source: owner 2026-12-10
- applies: core, mac, ios, tui
- evidence: test, journey
- critical: yes

spec[session.archive.close-owned-pane]
For a session with a Rex pane, Vapor MUST hide its cell only after the owning host confirms that the selected session's pane has closed. If ownership changes or remains uncertain, Vapor MUST leave the cell in place.
- status: proposed
- source: decisions/1113-stop-before-archive.md
- applies: core, mac, ios, tui
- evidence: test, journey
- critical: yes

spec[session.archive.list]
The app MUST show archived sessions in the same grid when the person switches to the archive, with unarchive in each cell's context menu.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test, journey

spec[session.archive.still-notifies+2]
Unanswered needs-you notifications opened before a session was stopped and archived MUST remain visible until resolved or dismissed.
- status: proposed
- source: decisions/1113-stop-before-archive.md
- applies: core, mac, ios, tui
- evidence: test

spec[session.marks.synced+2]
A session's pin, order, and archive state MUST survive restarts and agree across synced devices. Session marks MUST NOT carry a title override.
- status: proposed
- source: decisions/0915-titles-follow-chapters.md
- applies: core, mac, ios, tui
- evidence: test

spec[session.marks.order-converges+2]
Two devices with the same marks MUST agree on pins and the relative order of sessions the person positioned.
- status: proposed
- source: decisions/1102-rank-by-fractional-keys.md
- applies: core, mac, ios, tui
- evidence: test

spec[session.archive.person-turn-returns+2]
Resuming an archived session with a person's prompt MUST unarchive it to the live grid and start a new turn, while non-person updates MUST NOT unarchive it.
- status: proposed
- source: decisions/1113-stop-before-archive.md
- applies: core, mac, ios, tui
- evidence: test

spec[session.state.certainty]
A surface MUST draw a session state inferred from timing differently from a declared one, by glyph shape and words, not by colour alone.
- status: proposed
- source: decisions/1100-session-cell.md
- applies: mac, ios, tui
- evidence: test

spec[session.grid.scale]
The grid MUST stay within its frame budget while it lists 2,000 sessions.
- status: proposed
- source: decisions/1100-session-cell.md
- applies: mac
- evidence: budget

spec[mission.grid.section]
Missions MUST appear in a section above the sessions in the grid, and clicking one MUST open it in the right panel.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test, journey
- note: Milestone MVP

## Finding an open session on Mac

spec[session.grid.semantic]
The Mac window’s default grid MUST group open sessions by subject, leaving pins and positions the person chose in place. It MUST adapt to the session count and available space without requiring a filter.
- status: accepted
- source: owner 2026-12-16
- applies: mac
- evidence: test, journey
- note: Milestone MVP

spec[session.grid.embeddings]
When a local model and permitted text are available, Map on Mac MUST use on-device embeddings to group open sessions by subject.
- status: accepted
- source: owner 2026-12-17
- applies: mac
- evidence: test, journey

spec[session.grid.foreground]
Map MUST use a verified local model, limit the number of open sessions it embeds per pass, and stop this work when the grid leaves the foreground. Foreground grouping MAY run on battery power in Low Power Mode.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: mac
- evidence: test

spec[session.grid.basis]
Map MUST indicate whether embeddings contribute to the displayed order. While the model is loading, busy, or unavailable, the grid MUST let the person browse and open sessions without waiting.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: mac
- evidence: test, journey

spec[session.grid.private]
The grid MUST keep embeddings and subject colours on the device. When access to text ends, it MUST remove any grouping and colours derived from that text and reject late results.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: mac
- evidence: test

spec[session.grid.avatar]
In the Mac grid, session avatars MUST help the person recognize sessions that share a subject.
- status: accepted
- source: owner 2026-12-17
- applies: mac
- evidence: test, journey

spec[session.grid.topics]
When Map groups open sessions by topic, the Mac grid MUST name each topic and show which sessions belong to it without relying on colour alone.
- status: accepted
- source: owner 2026-12-17
- applies: mac
- evidence: test, journey

spec[session.grid.silhouette]
Each session MUST keep its avatar shape when its title, group, or state changes. Related sessions MUST share a colour cue independent of the glyph that shows state.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: mac
- evidence: test, journey

spec[session.grid.zoom]
The Mac grid MUST let the person zoom out to see more sessions and zoom in for detail without losing the selection. Each size MUST keep the title, state, latest permitted summary, and separate activity line legible when present.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: mac
- evidence: test, journey

spec[session.grid.identity]
The grid MUST keep each session recognizable and preserve the selected session through resizing, reordering, and state changes. Opening it MUST show its latest permitted activity.
- status: proposed
- source: decisions/1115-finding-an-open-session.md
- applies: mac
- evidence: test, journey

spec[session.grid.recent]
The grid MUST offer a view by latest activity for open sessions the person has neither pinned nor positioned. Switching views MUST preserve the selection and saved order.
- status: proposed
- source: decisions/1115-finding-an-open-session.md
- applies: mac
- evidence: test, journey

spec[session.grid.fallback]
Grouping MUST use only information the person may read. When text or a local model is unavailable, the grid MUST let the person find and open sessions without a model call.
- status: proposed
- source: decisions/1115-finding-an-open-session.md
- applies: mac
- evidence: test, journey

spec[session.grid.keep-finished]
The main grid MUST keep a session visible when a turn finishes and let the person reach ended sessions through its history. A client exit or failure alone MUST NOT archive a session or count as an intentional close.
- status: accepted
- source: owner 2026-12-16
- applies: mac
- evidence: test, journey
- note: Milestone MVP

spec[session.grid.set-aside]
If a person sets a session aside, the grid MUST let them bring it back. These actions MUST NOT stop work, close a pane, archive the session, or dismiss a request.
- status: proposed
- source: decisions/1115-finding-an-open-session.md
- applies: mac
- evidence: test, journey

spec[session.grid.compare]
Grid evaluations MUST include snapshots of realistic work over time. Each layout under comparison MUST receive the same sessions and updates, limited to what was known at each snapshot.
- status: accepted
- source: owner 2026-12-16
- applies: mac
- evidence: test, journey

## The session panel

spec[session.panel.open]
Clicking a session cell MUST open the session's timeline in a panel on the right.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: journey
- note: Milestone MVP

spec[session.panel.terminal-button]
The session panel's header MUST hold a button beside the title that opens the session in Rex, with the tooltip "Open in Rex".
- status: accepted
- source: owner 2026-12-08
- applies: mac
- evidence: test, journey

spec[session.turn.model-mark]
Each turn MUST show its model by family name without a version, with a bar of fixed width beneath the name that shows the turn's effort.
- status: accepted
- source: owner 2026-12-08
- applies: trail-ui, mac, ios, tui
- evidence: test

spec[fuel.turn.bar+2]
Each turn MUST show its measured Fuel beside a gauge that compares its usage with the distribution for turns.
- status: accepted
- source: owner 2026-12-10
- applies: trail-ui, mac, ios, tui
- evidence: test

spec[session.stats.widget]
The session panel MUST show the session's turns, fuel, top three models with their shares, and active time in a floating widget at its top right.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test, journey

spec[session.stats.relative]
The stats widget's bars MUST compare the session with all of the person's sessions and say which sessions the comparison covers.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios, tui
- evidence: test

spec[session.stats.text-equivalent]
Every statistic drawn as a bar MUST also be available as text to assistive technology.
- status: proposed
- source: decisions/1104-stats-bullet-bars.md
- applies: mac, ios, tui
- evidence: test

spec[ui.motion.values-animate]
Changes to numbers and bar lengths MUST animate unless the person has asked the system to reduce motion.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test

spec[ui.motion.reduced]
When the person has asked the system to reduce motion, the app MUST replace movement with a crossfade or an instant change, and MUST apply a change of that setting without a restart.
- status: proposed
- source: decisions/1104-stats-bullet-bars.md
- applies: mac, ios
- evidence: test

spec[ui.motion.no-layout]
A data update that animates a number or a bar MUST NOT cause a layout pass of the grid or the timeline.
- status: proposed
- source: decisions/1104-stats-bullet-bars.md
- applies: mac, ios
- evidence: budget

## The shared panel

The Field panel is the internal name for the shared panel. [Panel layout](launch.md#the-shared-panel) replaces the following three retired placements.

spec[field.panel.beside-session]
The app MUST be able to show a Field panel to the right of the session or mission panel.
- status: retired
- source: owner 2026-12-08
- applies: mac, ios
- evidence: journey
- replaced-by: field.panel.above-title

spec[field.panel.three-columns]
When the window is wide enough and the Field panel is open, the grid, the session or mission, and the Field panel MUST open as three columns of equal width.
- status: retired
- source: owner 2026-12-08
- applies: mac
- evidence: test
- replaced-by: field.panel.above-title

spec[field.panel.bottom-when-narrow]
When the window is too narrow for three columns, or on a phone, the Field panel MUST show as a bottom panel.
- status: retired
- source: owner 2026-12-08
- applies: mac, ios
- evidence: test
- replaced-by: field.panel.above-title

spec[ui.panel.resizable]
Every panel of the main window MUST be resizable, and the sizes MUST be remembered for each session view.
- status: accepted
- source: owner 2026-12-08
- applies: mac
- evidence: test
- note: Milestone MVP

spec[field.tab.several]
The Field panel MUST hold several tabs.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios, tui
- evidence: test
- note: Milestone MVP

spec[field.tab.forum-pinned+2]
A session’s default Forum pin MUST open its projects in Forum. A person or authorized agent MUST be able to remove the pin and leave the panel empty.
- status: accepted
- source: owner 2026-12-16
- applies: mac, ios, tui, forum
- evidence: test, journey
- note: Milestone MVP

spec[field.agent.tabs+2]
Within its authorized session or mission, an agent MUST be able to open, focus, pin, rename, reorder, unpin, and close tabs in that panel.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test
- note: Milestone MVP

spec[field.agent.visibility+2]
An agent MAY request that its panel open or close. While any pinned tab remains, the panel MUST stay visible when the person views that session or mission, even when collapsed.
- status: accepted
- source: owner 2026-12-16
- applies: core, mac, ios, tui
- evidence: test
- note: Milestone MVP

spec[field.agent.own-session-only]
Under a session token, Vapor MUST refuse a Field panel command for any session other than the token's own.
- status: proposed
- source: decisions/1105-agent-arranges-tabs-live.md
- applies: core
- evidence: test
- critical: yes

spec[field.agent.instructed+2]
Vapor MUST teach agents how to arrange tabs for a session or mission and how to present work there with Forum pages, diagrams, and links.
- status: accepted
- source: owner 2026-12-16
- applies: core
- evidence: test
- note: Milestone MVP

spec[field.person.wins]
When the person and the session's agent disagree about the Field panel's visibility or tabs, the person's choice MUST apply.
- status: proposed
- source: decisions/1106-person-arrangement-wins.md
- applies: core, mac, ios
- evidence: test
- critical: yes

spec[field.agent.no-reopen]
Vapor MUST refuse an agent's request to reopen a tab the person closed.
- status: proposed
- source: decisions/1106-person-arrangement-wins.md
- applies: core
- evidence: test

spec[field.agent.yields-focus]
An agent's focus change MUST NOT apply while the person is working in that Field panel or typing in that session.
- status: proposed
- source: decisions/1106-person-arrangement-wins.md
- applies: core, mac
- evidence: test

spec[field.agent.limits]
Vapor MUST cap how many tabs a session's agent holds open and how often it may change them.
- status: proposed
- source: decisions/1105-agent-arranges-tabs-live.md
- applies: core
- evidence: test

spec[field.tab.no-content]
A Field panel tab record MUST hold references to views, to pages a session showed, or to browser tabs, and never a view's results, session content, or a URL.
- status: proposed
- source: decisions/1105-agent-arranges-tabs-live.md
- applies: core
- evidence: test

spec[field.present.agent-tab]
A page that a session shows the person as part of its response MUST open in the Field panel only as an agent-opened tab, under the agent's tab limits and the person's arrangement.
- status: proposed
- source: decisions/1111-presentation-opens-an-agent-tab.md
- applies: core, mac
- evidence: test, journey

spec[field.tab.host-reports]
The app MUST report each Field panel tab's size, visibility, and first-responder state to the tab's content, and MUST keep its published list of reserved shortcuts out of a web or browser tab.
- status: proposed
- source: decisions/1111-presentation-opens-an-agent-tab.md
- applies: mac
- evidence: test

spec[field.tab.origin-chrome]
A `web` or `browser` Field panel tab MUST render inside fixed host chrome showing the current origin and any Vapor Browser profile. Tab content MUST NOT hide, spoof, or draw over that chrome.
- status: proposed
- source: decisions/1111-presentation-opens-an-agent-tab.md
- applies: mac, ios, browser, ui
- evidence: test
- critical: yes

## Project chips

spec[ui.chip.project-colour]
Each project MUST have a colour chip from a palette of visually distinct colours, assigned so that the most distinct colours are used first.
- status: accepted
- source: owner 2026-12-08
- applies: ui, mac, ios, tui
- evidence: test

spec[ui.chip.first-seen-order]
Vapor MUST assign palette colours to projects in the order each project was first seen on any host.
- status: proposed
- source: decisions/1108-project-colour-is-stored.md
- applies: core, ui
- evidence: test

spec[ui.chip.colour-stable]
A project's chip colour MUST stay the same across restarts and devices until the person changes it.
- status: proposed
- source: decisions/1108-project-colour-is-stored.md
- applies: core, mac, ios, tui
- evidence: test

spec[ui.chip.not-colour-alone]
A project chip MUST show the project's name, so colour never identifies a project alone.
- status: proposed
- source: decisions/1108-project-colour-is-stored.md
- applies: ui, mac, ios, tui
- evidence: test

spec[ui.panel.on-device]
Panel sizes, grid density, and answer drafts MUST stay on the device and MUST NOT sync.
- status: proposed
- source: decisions/1112-panel-sizes-on-the-device.md
- applies: mac, ios
- evidence: test

## The menu bar

spec[session.menu-bar.summaries]
Each menu bar row MUST show the summary of the session's newest response and, while the session works, the summary of its thinking and tool calls.
- status: accepted
- source: owner 2026-12-08
- applies: mac
- evidence: test, journey
- note: Milestone MVP

spec[session.menu-bar.last-turn]
When a session's turn has ended, its menu bar row MUST show the summary of that turn and a way to answer what needs the person without leaving the menu bar.
- status: accepted
- source: owner 2026-12-08
- applies: mac
- evidence: test, journey
- note: Milestone MVP

spec[session.menu-bar.opens-app]
Clicking a menu bar row MUST open the Vapor app at that session.
- status: accepted
- source: owner 2026-12-08
- applies: mac
- evidence: journey
- note: Milestone MVP

spec[needs-you.answer.draft-kept]
An answer that has not been delivered MUST stay on the device until delivery is confirmed or the person discards it.
- status: proposed
- source: decisions/1109-inline-answers-grouped.md
- applies: mac, ios, tui
- evidence: test
- critical: yes

spec[needs-you.answer.once]
A surface MUST resend an uncertain answer only with its original request id and only after reading that the record is still open.
- status: proposed
- source: decisions/1109-inline-answers-grouped.md
- applies: mac, ios, tui
- evidence: test
- critical: yes

spec[needs-you.answer.failure-said]
When an answer cannot be delivered, the surface MUST say why and offer another way to give it.
- status: proposed
- source: decisions/1109-inline-answers-grouped.md
- applies: mac, ios, tui
- evidence: test, journey

## Mission editing

spec[mission.edit.chat]
A person MUST be able to edit a mission by chatting with a medium-tier model run through Vapor's helper facility.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios, tui
- evidence: test, journey
- note: Milestone MVP

spec[mission.edit.proposal]
A chat edit MUST change a mission only when the person accepts the proposed change.
- status: proposed
- source: decisions/1110-mission-edit-returns-a-proposal.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[mission.edit.guarded+2]
An accepted chat edit MUST apply as a person-locked definition patch against the expected definition version rather than mutating running mission state mid-step, and MUST be refused if the definition changed since the proposal.
- status: proposed
- source: decisions/1110-mission-edit-returns-a-proposal.md
- applies: core
- evidence: test

spec[mission.edit.metered+2]
Each chat edit call MUST run under the UI helper cap of 3 fuel and 60 seconds rather than the mission's remaining fuel budget, even when the mission has no fuel budget or has spent its budget. Its fuel MUST be shown in the edit view and recorded as overhead, never as a session.
- status: proposed
- source: decisions/1110-mission-edit-returns-a-proposal.md
- applies: core, mac
- evidence: test

## Accessibility and surfaces

spec[ui.search.screen]
The Vapor app MUST offer a search screen over sessions, turns, and Forum posts that opens a hit beside the grid and shows how much of the index its results cover.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: mac, ios, tui
- evidence: test, journey
- note: The search index, its ranking, and its named queries are in `search.md`.

spec[ui.grid.assistive]
Every action on a grid cell MUST be available to assistive technology as a named action.
- status: proposed
- source: decisions/1100-session-cell.md
- applies: mac, ios
- evidence: test

spec[ui.app.shared-contracts]
The iOS app and the terminal UI MUST draw cells, marks, chips, stats, and answers from the same component contracts and fixtures as the Mac app.
- status: proposed
- source: decisions/1100-session-cell.md
- applies: ui, ios, tui
- evidence: test

## Navigation and settings

spec[ui.navigation.compact-detail]
At wide sizes, the app MUST show the session list and selected detail side by side. At compact sizes it MUST push into the detail and support the platform back gesture on touch screens.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios
- evidence: test, journey

spec[ui.navigation.touch-sheets]
Mobile surfaces SHOULD present menus and temporary control panels in bottom sheets within reach of the lower half of the screen.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios
- evidence: test, journey

spec[ui.row.context-actions]
A dense session list MUST reveal its action button on hover on desktop and offer the same actions by right-click. On touch screens, it MUST offer swipe actions and long press to open the full menu in a bottom sheet.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios
- evidence: test, journey

spec[ui.settings.findability]
Settings MUST explain each option, put commonly used choices first and group advanced options separately.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui
- evidence: test, journey

spec[ui.navigation.field-shortcut+2]
Command-J MUST expand or collapse the panel above the selected session or mission title on an Apple keyboard, including an attached tablet keyboard.
- status: accepted
- source: owner 2026-12-16
- applies: mac, ios
- evidence: test, journey
- note: Milestone MVP

## Choosing a model

spec[ui.model.open]
Command-/ MUST open the model selector on an Apple keyboard, including an attached tablet keyboard.
- status: accepted
- source: owner 2026-12-10
- applies: mac, ios
- evidence: test, journey

spec[ui.model.choices]
The selector MUST show Auto, Frontier, Standard and Light in that order. Auto follows routing rules. Each tier uses the routing rules to select an eligible model in that tier.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, core
- evidence: test, journey

spec[ui.model.families]
The selector MUST offer Fable, Astra and Carbon under Frontier, Opus, Neon and Sol under Standard, and Sonnet, Terra and Hydrogen under Light.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, core
- evidence: test

spec[ui.model.detail]
Right Arrow on a model tier MUST open its model list. A person using touch MUST be able to open the same list with a trailing chevron.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui
- evidence: test, journey

spec[ui.model.ultra-footer]
The model selector MUST show an Ultra switch in its footer. Command-period MUST toggle that switch while the selector is open on an Apple keyboard.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios
- evidence: test, journey

spec[ui.model.device-choice]
A device MUST remember its most recent model choice and Ultra setting for the next prompt on that device.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui
- evidence: test, journey

## Working with a running session

These requirements apply to every running session, including work started from a terminal or a single prompt. [Decision 1114](../decisions/1114-live-session-controls.md) describes what to verify separately in the window, menu, and mobile app.

spec[session.live.window]
In the desktop window, the person MUST be able to see live activity, reply, queue a follow-up, steer the current turn, and answer questions and approval requests.
- status: accepted
- source: owner 2026-12-14
- applies: mac, windows, linux
- evidence: test, journey
- critical: yes
- note: Milestone MVP (mac)

spec[session.live.menu]
Without leaving the menu bar or tray, the person MUST be able to see live activity, reply, queue a follow-up, steer, and answer questions and approval requests.
- status: accepted
- source: owner 2026-12-14
- applies: mac, windows, linux
- evidence: test, journey
- critical: yes
- note: Milestone MVP (mac)

spec[session.live.phone]
In the mobile app, the person MUST be able to see live activity, reply, queue a follow-up, steer the current turn, and answer questions and approval requests.
- status: accepted
- source: owner 2026-12-14
- applies: ios, android
- evidence: test, journey
- critical: yes
- note: Milestone MVP (ios)

### Activity and replies

spec[session.live.activity]
While a session works, the app MUST update its activity line from public client signals without a manual refresh. If the only signal is that work continues, the app MUST show that state without guessing the activity.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey

spec[session.live.reply]
A reply MUST continue the selected conversation on its owning host. Vapor MUST NOT substitute a new session, a mission wake, or a replacement conversation for the reply.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes

spec[session.live.queue]
A queued follow-up MUST wait in order for the session's next safe turn. The app MUST distinguish a queued follow-up from one the session received.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey

spec[session.live.steer]
Vapor MUST steer a running turn only on the person's explicit choice through a client channel that supports steering that turn. Without that capability or while a menu or permission prompt is open, Vapor MUST refuse steering and preserve the text without queuing it.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes

spec[session.live.question]
The app MUST offer the choices or text input that the open question specifies. The host MUST deliver the answer only to the asker for the question and revision the person saw.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes

### Delivery and access

spec[session.live.authority]
Before delivery, the host MUST verify the person and, for a paired device, its current grant for this session and action. Permission to view a session alone MUST NOT authorize a reply or decision.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes

spec[session.live.revocation]
When a pairing or grant is revoked, the host MUST refuse further delivery under it, including queued actions. The app MUST withdraw affected controls and private text and ignore late replies from that connection.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes

spec[session.live.outcome]
The app MUST distinguish refusal from an unknown outcome, explain the next step, and keep unsent text for the same authorized person. It MUST show delivery only after the selected session confirms receipt.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey

spec[session.live.retry]
After a lost reply, the app MUST check the original request before retrying and reuse its ID. The host MUST apply it at most once and refuse changed content or a stale target.
- status: proposed
- source: decisions/1114-live-session-controls.md
- applies: core, mac, windows, linux, ios, android
- evidence: test, journey
- critical: yes
