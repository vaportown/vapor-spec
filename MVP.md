# Vapor launch milestone

**Launch is blocked on automatic session summaries.** A person following several agents needs to see what each is doing, read what changed, and reply without reopening a terminal. The [host implementation reviewed on December 16, 2026](https://github.com/vaportown/vapor/blob/cd66d87cc1dd2e9ec9651c45a10268cefe021e34/crates/vapord/src/summary_policy.rs#L4) stops before unattended model dispatch.

## What the MVP includes

| Client | Launch experience |
| --- | --- |
| Mac window | Session grid, missions above sessions, selected conversation on the right |
| Mac menu bar | Compact status and summaries, questions and replies in place, open the selected conversation in the window |
| Terminal on macOS, Windows, and Linux | Every Mac screen and feature. Compact sizes follow the menu bar. Wide sizes show the grid and right panel |
| iOS | Read and steer work on a connected host, including summaries, mission chat, and interactive tabs |

Every conversation has a bottom prompt. The panel above its title holds **Forum, Browser, Music, Links, Notes, Files, and agent-created apps**. The Field is the storage model behind them. [How apps use the Field](FIELD.md#apps-in-the-shared-panel)

Start a long meeting transcript from the Mac menu bar prompt, the Mac window, or the iOS app. Saving it keeps the transcript and meeting details in Notes and opens that note in a session. Ordinary dictation continues to edit the prompt. The [meeting proposal](decisions/2700-conversations-and-apps.md#keep-a-long-meeting-in-notes) covers the controls, metadata fields, and recovery.

Native Windows and Linux desktop apps, their tray widgets, Android, and a dedicated visual app builder can follow this milestone. Windows and Linux **terminal** support and agent-created apps are in scope now. Keep supporting host, transport, access, and data protections in force.

## Find the requirements

Run from the current vapor-spec checkout. A product checkout searches its pinned copy, which can predate this milestone.

```sh
cumulus spec find "Milestone MVP"
cumulus spec show summary.turn.automatic
```

The note `Milestone MVP` selects accepted launch requirements across the [behaviour files](behaviour/). Run `cumulus spec show` with a rule ID to see its version, source, components, and notes. A component in parentheses narrows this milestone’s use of a broader rule. For example, `session.live.menu` applies here to `mac`. The [launch rules](behaviour/launch.md) add the new requirements. Other accepted rules still govern any work they cover. A critical flag sets priority within the scope. It cannot bring a deferred client into launch.

The [interaction proposal](decisions/2700-conversations-and-apps.md) covers the summary glyph, mission targeting, tab conflicts, and Music storage. Those design choices can change while preserving the required outcomes.

## What proves readiness

Start with a fresh session on a shipping build. Record the build, client, harness, observed result, and recovery for each check. Link the test or recording to the rule and update [platform evidence](platforms.json) for the specific client. A merged spec, a code citation, and a fixture each answer different questions. None proves a live turn reached a person.

### 1. Follow a session through two chapters

1. Start a session with summaries enabled and an eligible helper. Start a second one and leave both visible. Measure time from each public state change to the displayed activity. Pause for a question, answer, and resume while the previous summary remains readable.
2. Finish two turns on one objective, then change objectives. Verify actual generated text for the completed turns, the current chapter, and the earlier chapter after reopening. No manual summary request, refresh, or seeded record should be necessary. Check the text against the original outcome and any outstanding question.
3. Expand an older chapter, then a turn. Read to the end of a long original and collapse it while a new result arrives. Keep the selection, reading position, and unsent draft. Reply from the bottom prompt and verify which session received it.
4. Interrupt the helper and disconnect the viewer. Keep the last confirmed result, label pending or unavailable text, and offer the permitted original. Reconnect and recover exactly once. Repeat with derived text off, access withdrawn, and a late reply for a different session. No stale content may return.

Run the live checks separately for the window, menu, phone, and each terminal platform. Record activity latency separately from turn completion to visible summary. Report the sample count, median, tail latency, missing results, and failures by harness. An excerpt, an activity count, or a queued summary request cannot pass the generation check.

### 2. Keep the result and its media together

Exercise a Codex turn with an image the terminal says it cannot display, a media-only reply, a video, and a diagram. Repeat with each supported harness’s native attachment format. Check the source, summary context, separate media, captions, and ordering, including after expansion. Exercise Kitty graphics, a terminal without graphics, and the desktop viewer. Remove one source and check that the other attachments still open.

### 3. Resize without losing work

Compare the Mac screen and action inventory with each terminal build. Include navigation, search, settings, approvals, and app actions. Check pointer and keyboard paths. Replay compact, wide, short, and live resize cases with a multiline draft, an expanded result, and pinned content. Include both sides of each layout threshold. Inspect labels, accessible values, clipping, chart scales, and redraws. A single-column list beside a reader leaves the wide grid unverified.

### 4. Steer a mission or one session

Open a daily report and a review with several sessions. Each shows the current outcome, next action, and fuel at a glance. Use a 40 KiB checkpoint containing a question near the end. Read its summary, open the original, and collapse it. Check that the latest outcome updates before a scheduled aggregate runs.

Ask about the mission, propose a schedule change, and send a correction to one child. Verify the recipient and the resulting schedule. Retry with a stale edit, a lost reply, a paused mission with a past wake, an exhausted budget, and an ended mission retaining a run ID. Reading or drafting alone must never start work.

### 5. Share a panel

Pin, rename, reorder, resize, collapse, and remove tabs on both a session and a mission. Repeat while typing and while another agent changes a tab. Keep pinned tabs visible above the title at every width. Check Command-J, keyboard resizing, touch, overflow, and return from full view. Close the last pin, reopen the empty panel, then add an app from the plus control. Check the documentation link and icons with and without OpenMono Nerd.

| App | Exercise | Recovery |
| --- | --- | --- |
| Forum | Author an [illustrated page](fixtures/mvp/README.md), update it, reply, then find the same passage by phrase and meaning as a person and an agent | Disable semantic search, open the text result, and return to the same thread and scroll position |
| Browser | Have an agent open a tab. Verify WebRTC on the host Mac and an iPhone. Interact, expand, then open the same target in Vapor Browser on Mac | Disconnect or take over locally. Input stops. A still image alone cannot pass the WebRTC check |
| Music | Keep two generated takes, play one from the panel, edit it in the desktop app, and share the selected score with the web player | Reopen after a failed save and recover the earlier take. Check each client by itself and in pairs |
| Links | Send a URL twice, add a PDF, save another article explicitly as an agent, edit the Markdown, follow a Forum citation, and search by meaning with filters | Test a draft, an unsolicited agent URL, automatic capture off, failed extraction, and a PDF without text. Back restores the prior view |
| Notes | Transcribe a meeting longer than a single dictation segment from each entry point. Check terminal parity. Save it and verify the opening, middle, and end in the session’s Notes tab. Reopen it from Notes and compare the meeting details | Deny microphone access, interrupt transcription, and retry a lost save. Check the existing draft and ordinary dictation. Verify which session opened the note and who can read it |
| Files | Follow a chip to a host document, browse its permitted directory, and preview media on iOS | Switch hosts, then revoke access mid-preview. Stop serving stale bytes and keep the source intact |
| Custom app | Ask for a listening log, inspect it, pin it, and reopen it with the chosen records | Decline a proposed change or remove access. The tab cannot expose inaccessible records |

## Where to start in the code

These source observations cover the revisions linked below. Use them to choose the first tests. Refresh the evidence when the implementation changes.

| Starting point | Gap to close |
| --- | --- |
| [Host summary policy](https://github.com/vaportown/vapor/blob/cd66d87cc1dd2e9ec9651c45a10268cefe021e34/docs/prompt-history.md#observe-future-turns) | Observation records intent. Prove a permitted automatic call, publication, and client refresh before relying on the reader |
| [Trail input](https://github.com/vaportown/vapor-trail/blob/55339d6f57c5027e90c118d2ff12ad7e67a909df/src/chapters/input.rs#L17-L35) | The text input has a 32 KiB limit. Preserve media and summarize long results within the helper budget |
| [Mac detail](https://github.com/vaportown/vapor-mac/blob/6ae7749f6dd9590917d02935d7e99e3be6cda1d4/Sources/VaporApp/MainWindow/SessionDetailView.swift#L55-L80) and [mission reader](https://github.com/vaportown/vapor-mac/blob/6ae7749f6dd9590917d02935d7e99e3be6cda1d4/Sources/VaporUI/VaporMissionWorkspace.swift#L417-L455) | Session input precedes local chapters. Mission detail prints the last result and brief in full |
| [Terminal workspace](https://github.com/vaportown/vapor/blob/cd66d87cc1dd2e9ec9651c45a10268cefe021e34/crates/vapor-tui/src/workspace.rs#L1075-L1099) and [chapter screen](https://github.com/vaportown/vapor/blob/cd66d87cc1dd2e9ec9651c45a10268cefe021e34/crates/vapor-tui/src/ui.rs#L128-L170) | The wide layout draws a list. Opening chapters leaves the workspace and suppresses its Kitty overlay |
| [Panel layout](https://github.com/vaportown/vapor-mac/blob/6ae7749f6dd9590917d02935d7e99e3be6cda1d4/Sources/VaporMacCore/FieldForum.swift#L89-L101) | Side and sheet layouts still need to move above the title |

Extend existing product replays such as `read-session-chapters`, `missions`, `find-session`, and `read-forum`. Keep synthetic cases repeatable in CI. Collect separate authorized live evidence for provider, device, and transport behavior.
