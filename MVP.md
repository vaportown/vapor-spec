# Vapor launch milestone

This milestone was written for Vapor 0.7 and for Vapor for Mac, which is paused. Vapor 0.8 is one terminal screen in Rex, and its own [SPEC.md](https://github.com/vaportown/vapor/blob/main/SPEC.md) holds its requirements. The commands below that name `../vapor` need a checkout of the tag v0.7.85, because 0.8 has no `.spec` pin.

**Launch remains open.** A person following several agents needs to see what each is doing, read what changed, and reply without reopening a terminal. The [host can summarize new conversations after local opt-in](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/docs/prompt-history.md#automatically-summarize-new-conversations). Verify live accuracy and delivery time, paired access to saved work, and interactive Browser tabs on the shipping clients.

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

## Find missing evidence by client

From this checkout, point the [coverage check](scripts/mvp-coverage.py) at the product checkouts you want to compare. Each needs a `.spec` pin.

```sh
python3 scripts/mvp-coverage.py ../vapor ../vapor-mac ../vapor-trail ../vapor-ui ../vapor-browser ../vaportown ../vapor-forum ../vapor-music
python3 scripts/mvp-coverage.py --critical --component tui --require-verified ../vapor
python3 scripts/mvp-coverage.py --critical --component ios --require-client-markers ../vapor-mac
```

The first command lists gaps by requirement and component, critical first. It follows the milestone’s client limits. A Windows desktop marker cannot satisfy a terminal requirement. A component with no supplied pin stays visible as `unpinned`. The second command exits 1 if any critical terminal requirement lacks a verification marker. Use `--json` for the full list, verification marker locations and repository pins.

The third command checks the iPhone target. Mac and iOS share a repository, so Cumulus can count a Mac replay for both. The report lists verified rows with no marker in the relevant client separately. For example, a chapter test under `Tests/VaporMacCoreTests` can prove shared logic. A test under `Sources/VaporApp` can exercise the Mac window. Neither shows what happened on iPhone.

Use `--require-client-markers` to fail on any gap above or a missing marker in a selected client target. The JSON field `client_markers` lists the matching locations within the declared repository.

| Client | Where the check looks |
| --- | --- |
| Mac | `Sources/VaporApp/` and `Tests/VaporAppTests/` |
| iOS | `Sources/VaporIOS/` and `ios/` |
| Terminal | `crates/vapor-tui/` |

A missing marker can mean missing work or missing evidence. Shared tests and external runners may still exercise a client. Inspect the referenced tests and replay the [launch journeys](#what-proves-readiness) on the shipping versions. A marker alone cannot prove a client is ready.

### Split verification across agents

Give each agent a journey and the clients it can run. Start with one real result and one interruption. Keep a single owner for the shared contract and release pins. When two changes touch the same request or reader, replay them together after integration.

| Use `--journey` with | Start with | Then interrupt it |
| --- | --- | --- |
| `history` | Follow two chapters and reply | Disconnect during generation, then reopen |
| `media` | Read the result and its labelled media | Use a terminal without inline rendering |
| `navigation` | Move focus, change size and check settings | Keep a draft while rows move or permission changes |
| `controls` | Queue two prompts, steer one turn and answer a request | Change the recipient or lose the acknowledgement |
| `missions` | Read the latest state and edit by chat | Retry after a competing schedule edit |
| `panel` | Pin and reorder shared tabs, then try a custom app | Remove a pinned tab from a second client |
| `forum`, `browser`, `links`, `notes`, `files` | Use the corresponding [panel exercise](#5-share-a-panel) | Run its recovery case on each client |
| `music` | Follow the same take across the panel, desktop and web | Reopen after an interrupted edit |

Each requirement has one primary journey for dividing the work. The JSON report includes `journey` on every row. Run the full report before release to cover all clients and dependencies. The coverage tests reject unassigned requirements and overlaps.

The `controls` filter covers the Mac window, menu and iPhone. Also check terminal parity under `navigation` and verify the effect at the host using the [live session scenarios](decisions/1114-live-session-controls.md). A client marker cannot establish which turn received a message.

```sh
python3 scripts/mvp-coverage.py --journey controls --component mac --require-client-markers ../vapor-mac
python3 scripts/mvp-coverage.py --journey history --json ../vapor ../vapor-mac ../vapor-trail
```

## Check a local installation

Run `vapor daemon status` and `vapor --version` on the host. The active daemon can be older than the installed command while sessions are open. Let those sessions finish before testing features that require the new daemon.

On a compatible host, check `vapor history auto-summaries status` or **Automatic summaries on this Mac** in Settings. The person chooses Claude Code alone or includes Codex and Antigravity, then sets daily and per-turn fuel limits. With permission, Vapor sends scrubbed text and attachment labels to Claude Sonnet. Start a new conversation after opting in. A local excerpt can appear without a model call. Check for a generated summary and compare it with the original, even when the ✦ marker appears.

In `vapor tui`, press **1** for Sessions. Press **x** to open or collapse the current original. Press **.** and choose **Read chapters**, then use **←** and **→** to move between chapters. **Enter** expands or collapses a chapter’s turns. Check [meeting capture and recovery](FIELD.md#keep-a-meeting-in-notes) separately from dictation.

### Try the keyboard and touch controls

Test the [navigation rules](behaviour/launch.md#keyboard-and-touch-navigation) in the Mac window, menu bar, terminal, and iOS app. On iOS, repeat the keyboard pass with an attached keyboard.

1. Write a two-line draft. Move the caret, including during text composition. Dismiss a selector, then leave the prompt. Verify each key affects only the active control.
2. Use arrows to cross a short row and a section boundary. Resize to one column, refresh the list, and reverse direction. Check which item stays visible and which opens on Return.
3. Reopen the editor for the original destination. Check the draft and confirm nothing was sent. Repeat after a failed send.
4. On a phone, finish editing and open row actions by touch. Check the smallest supported width, enlarged text, and screen reader labels. Keep the way back within reach above the keyboard.

### Check a setting after leaving Vapor

Use a test device or a simulated system service to check [settings controlled by the operating system](behaviour/launch.md#settings-controlled-by-the-operating-system).

1. Open Settings with microphone access denied. Grant access outside Vapor and return while an earlier check is still waiting. Release that reply last. Repeat after revoking access. Both the permission row and the next recording action should reflect the latest decision.
2. On Mac, turn on **Open Vapor at login**. Delay confirmation and try the switch again. Verify one request, a visible pending choice, and the confirmed state. Repeat for turning it off, approval in Login Items, and a failed request.
3. On iPhone, keep the device registered with the relay and disable notifications in iOS. Check that Vapor explains the block even if a relay update arrives late. Restore access and return. Refreshing any of these views should never trigger a permission prompt or a settings change.

## What proves readiness

Start with a fresh session on a shipping build. Record the build, client, harness, observed result, and recovery for each check. Link the test or recording to the rule and update [platform evidence](platforms.json) for the specific client. A merged spec, a code citation, and a fixture each answer different questions. None proves a live turn reached a person.

### 1. Follow a session through two chapters

1. Start a session with summaries enabled and an eligible helper. Start a second one and leave both visible. Measure time from each public state change to the displayed activity. Pause for a question, answer, and resume while the previous summary remains readable.
2. Finish two turns on one objective, then change objectives. Verify actual generated text for the completed turns, the current chapter, and the earlier chapter after reopening. No manual summary request, refresh, or seeded record should be necessary. Check the text against the original outcome and any outstanding question.
3. Expand an older chapter, then a turn. Read to the end of a long original and collapse it while a new result arrives. Keep the selection, reading position, and unsent draft. Reply from the bottom prompt and verify which session received it.
4. Interrupt the helper and disconnect the viewer. Keep the last confirmed result, label pending or unavailable text, and offer the permitted original. Reconnect and recover exactly once. Repeat with derived text off, access withdrawn, and a late reply for a different session. No stale content may return.
5. Interrupt a turn and complete the next one. Check the interruption stays visible and the helper only receives the completed turn. Continue a repair from the same review on another subscription. Confirm the chapter boundary and check that the summary adds no unrequested follow-up.

Run the live checks separately for the window, menu, phone, and each terminal platform. Record activity latency separately from turn completion to visible summary. Report the sample count, median, tail latency, missing results, and failures by harness. An excerpt, an activity count, or a queued summary request cannot pass the generation check.

### 2. Keep the result and its media together

Exercise a Codex turn with an image the terminal says it cannot display, a media-only reply, a video, and a diagram. Repeat with each supported harness’s native attachment format. Check the source, summary context, separate media, captions, and ordering, including after expansion. Exercise Kitty graphics, a terminal without graphics, and the desktop viewer. Remove one source and check that the other attachments still open.

### 3. Resize without losing work

Compare the Mac screen and action inventory with each terminal build. Include navigation, search, settings, approvals, and app actions. Check pointer and keyboard paths. Replay compact, wide, short, and live resize cases with a multiline draft, an expanded result, and pinned content. Include both sides of each layout threshold. Inspect labels, accessible values, clipping, chart scales, and redraws. A single-column list beside a reader leaves the wide grid unverified.

In the Mac window, [compare the same sessions over time](fixtures/session-grid/README.md). Find a recent result by subject without setting a filter. Repeat by time, then change the window size while another session finishes. Check which conversation opens and where the draft goes.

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
| Notes | Transcribe a meeting longer than a single dictation segment from each entry point. Check terminal parity. Save it and verify the opening, middle, and end in the session’s Notes tab. Reopen it from Notes and compare the meeting details | Deny microphone access, interrupt transcription, and retry a lost save. Check the existing draft and ordinary dictation. Verify which session opened the note and who can read it. Remove the session and recover the transcript from Notes |
| Files | Follow a chip to a host document, browse its permitted directory, and preview media on iOS | Switch hosts, then revoke access mid-preview. Stop serving stale bytes and keep the source intact |
| Custom app | Ask for a listening log, inspect it, pin it, and reopen it with the chosen records | Decline a proposed change or remove access. The tab cannot expose inaccessible records |

### 6. Follow one piece from the panel to the web

1. Start a disposable session with an existing tab. Save a project with a credited part. Interrupt the tab update after saving the files and try again. Keep the original project and audio IDs. One Music tab should appear alongside the existing tab.
2. Export the project, open it in Studio and change the credited part by hand. Save the edit as another take. Open each tab. The original should still have its credit and sound as before. Repeating either save should leave two takes.
3. With the edit in focus, ask for a link to the original. Check that the address carries only the selected score. Local file IDs, credits, drafts and other takes stay off the link. Play it in a fresh browser with the keyboard and by touch. Repeat for the edit. Check that reading the two links left the panel order and selection alone.
4. Close the session. Check that the exported project opens independently, the link plays without access to the host, and the saved score can be reopened in Vapor.

## What has been checked

These checks use synthetic work. The December 17 checks include the published host and changes on main. Earlier results cover [host 0.7.45](https://github.com/vaportown/vapor/tree/402da9db5559d2e67ac4e537794d5afaa19f29df), [Mac 0.14.58](https://github.com/vaportown/vapor-mac/releases/tag/v0.14.58) and the revisions below. Record the installed client, active host and helper for each live check.

| Evidence | What to verify next |
| --- | --- |
| [Host 0.7.49](https://github.com/vaportown/vapor/releases/tag/v0.7.49) includes Trail 0.6.12 and [oversized turn recovery](https://github.com/vaportown/vapor/pull/582). The signed manifest, Mac archive and isolated startup passed. | Check the running host version separately. An update can stay staged while sessions are open. Verify the skipped turn and next summary on the active host. |
| [Terminal activity](https://github.com/vaportown/vapor/pull/587) and [chapter continuity](https://github.com/vaportown/vapor/pull/590) landed after 0.7.49. The Linux terminal received all 60 synthetic events with a 95th percentile under 18 ms across the three harness fixtures. | Check the first update after idle, a long turn and earlier chapter navigation on each shipping platform. Measure the time from the real harness separately. |
| [Keyboard navigation](https://github.com/vaportown/vapor-mac/pull/452) and [iPhone Mission questions](https://github.com/vaportown/vapor-mac/pull/453) passed the Apple checks. The latter opens a discussion on the selected Mac without starting a Mission pass. | Check the installed Mac with a keyboard and the paired iPhone with touch. Verify the intended conversation when replying, queueing or steering an existing session. |
| [Trail 0.6.12](https://github.com/vaportown/vapor-trail/releases/tag/v0.6.12) can verify a turn over the size limit without returning its text. The [revision check](https://github.com/vaportown/vapor-trail/blob/e0df04bc9bb4d4633c0aa67519601c9cc83bbdeb/src/chapters/input.rs) covers the entire turn. | Check that the installed host explains the skipped turn, spends no fuel on it and summarizes the next eligible reply. Change a byte in the middle of the large turn and check that the previous result disappears. |
| [Trail](https://github.com/vaportown/vapor-trail/pull/73) and [host](https://github.com/vaportown/vapor/pull/595) source builds handled 33 and 2,048 prompts grouped into one Codex turn. Each replay showed a local size notice, sent only the next turn to a synthetic helper and withdrew its summary when the last follow-up changed. | Test the matching released binaries together. Trail 0.6.12 alone cannot recover this case. |
| The [Windows preview](https://github.com/vaportown/vapor/actions/runs/49982538257/job/154066802663) passed 134 headless session tests. The extracted build opened a reader at 120 columns, entered search at 48 and quit in a Windows pseudoconsole. | Install a signed release with Trail. Verify local history, native media, input, resizing and parity with the Mac. |
| The [terminal Mission tests](https://github.com/vaportown/vapor/commit/043e85fc057112da3332cdb04d8bac63591bf391) cover separate drafts, uncertain delivery and opening an earlier turn. The [host change](https://github.com/vaportown/vapor/commit/54f10a3affb5d41badfe471d07c1866890563450) keeps a short Mission result separate from the original. | Compare the generated outcome and unanswered question with the original. Change the summary policy with the result open. The preview should disappear without losing the draft. |
| The [iPhone meeting recovery change](https://github.com/vaportown/vapor-mac/commit/355f16fa76a7a907e0d34a5ff4fbdaa122b28255) keeps a device recording available in All notes after the session closes. | Test a long call, an interruption, changing the selected Mac and signing out. Verify paired access separately from device storage. |
| The [Music 2.12.1 package test](https://github.com/vaportown/vapor-music/pull/56) reopened a project in Studio’s editing code, kept a second take and reproduced both previews from score links. In a separate session on host 0.7.49, repeat saves preserved the existing tab and left two Music tabs. | Exercise the standalone desktop app, a physical phone and a closed session. Compare the original and edited take after reopening. |
| The [host checks](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/scripts/test-mission-lifecycle.py) use a fixture helper to exercise consent, a second chapter, duplicate delivery, interruption recovery and an answer arriving after withdrawal. | Compare live model replies with the original turns. Look for invented requests, missed repairs and incorrect chapter breaks. Measure when the first status and summary appear on every client. |
| [Attachment checks](https://github.com/vaportown/vapor/pull/593) on the host source retained all 32 labels in order, including with a 40 KiB reply. The short label budget previously left only nine. Media bytes stayed local. | Check that a released host shows each caption beside the correct media. Try missing files and revoke access during a preview. |
| [Mac session detail](https://github.com/vaportown/vapor-mac/blob/6ea47ce187471675e3f1de26790dc6d4644c7b0f/Sources/VaporApp/MainWindow/SessionDetailView.swift) and the [mission reader](https://github.com/vaportown/vapor-mac/blob/6ea47ce187471675e3f1de26790dc6d4644c7b0f/Sources/VaporUI/VaporMissionWorkspace.swift) have conversation controls and compact results. | Switch between a mission and a child with two unsent drafts. Repeat in the menu bar and on a paired phone. |
| [Terminal journeys](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/crates/vapor-tui/tests/session_journey.rs) exercise the grid, original replies, voice segments, a lost Notes receipt, All notes and recovery after a file disappears. | Check native input, scrolling and actual media rendering on each terminal platform with and without image support. |
| [The iPhone reader](https://github.com/vaportown/vapor-mac/blob/45e1bb3acd397f7be2434ba4b6de639b0a9dd525/Sources/VaporMacCore/MeetingNote.swift) keeps transcripts on the device. The [host replay](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/scripts/test-panel-readers.py) repeats a save after a lost receipt. It also removes a session and checks that the local person can find, read and forget its meeting. A new pin or save still needs a session. | Record a meeting on each device with permission. Test both sides of a call. The Apple recorder uses the microphone. Confirm remote participants are audible in the saved transcript. Check the beginning, middle and end after an interruption. Check destination changes and paired access separately from a local iPhone save. |
| [Mac panel tests](https://github.com/vaportown/vapor-mac/blob/45e1bb3acd397f7be2434ba4b6de639b0a9dd525/Tests/VaporAppTests/PanelLibraryTests.swift) cover saved reading and playback. [File checks](https://github.com/vaportown/vapor-mac/blob/45e1bb3acd397f7be2434ba4b6de639b0a9dd525/Tests/VaporAppTests/PanelFileTests.swift) cover previews. [Sketch tests](https://github.com/vaportown/vapor-mac/blob/45e1bb3acd397f7be2434ba4b6de639b0a9dd525/Tests/VaporAppTests/MarkdownSketchTests.swift) exercise diagrams in Markdown. | Open a Forum citation, return to the passage and compare the diagram with its text description at menu bar width. Pair an iPhone, change hosts and revoke access with a preview open. |
| [Browser](https://github.com/vaportown/vapor-browser/blob/86223de800c6daff1e1472bf7cc318bcf45bb435/Sources/VaporBrowserCore/SessionArticle.swift) can extract an open article for an explicit save. | Read an article from a user message and follow a saved citation from Forum. A saved address alone has no article text. Test a page that resists extraction. |
| The [PDF importer](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/crates/vapor/src/panel/pdf.rs) uses local `pdftotext` on explicitly supplied bytes. A synthetic three-page PDF with a blank second page returned the search hit on page three. | Check missing tools and image-only PDFs. Offer to keep the address when text extraction is unavailable. |
| A [hosted WebKit test](https://github.com/vaportown/vapor-browser/blob/5a64a36ffd0d28e4ee1b769b09dd66ed648ce2d5/Tests/VaporBrowserRemoteViewTests/RemoteViewPeerTests.swift) sent pointer and text input over two WebRTC peers on a simulated network. The receiver decoded the changed page. The [run](https://github.com/vaportown/vapor-browser/actions/runs/49910600394) also checked stale input after resizing and a dropped connection. | Interactive browsing in the Mac and iPhone panels still needs a live view channel. Check consent, local takeover, disconnects and opening the same tab in the desktop app. |
| The [deployed player](https://github.com/vaportown/vaportown/actions/runs/49980165153) uses Music 2.12.1. In a [local web build](https://github.com/vaportown/vaportown/tree/e18e5909d66470c5c5bb3eb25de780e9a16d1459), both links produced audio at 320, 390 and 1280 pixels. The test used touch and keyboard input in headless Chromium. | Repeat on the public player and a physical phone. Listen for the changed part, check the player controls during rotation and verify the link works with no signed-in session. |

Extend existing product replays such as `read-session-chapters`, `missions`, `find-session`, and `read-forum`. Keep synthetic cases repeatable in CI. Collect separate authorized live evidence for provider, device, and transport behavior.
