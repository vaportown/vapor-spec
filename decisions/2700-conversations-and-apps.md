# 2700. Read work and steer it from one conversation

## Status

proposed

## Context

A person following several agents needs to know what changed, whether to intervene, and where to reply. A scheduled report adds another question. Which result belongs to which run? A long checkpoint can bury both the answer and the next action.

The [launch scope](../MVP.md) sets the outcomes. This proposal describes one way to achieve them. The examples use synthetic work.

## Decision

### Choose what a reply changes

A session is one conversation. A mission is a continuing objective with its own history, settings, and one or more sessions over time. A new one-off conversation gets a session row. Keeping it as a mission preserves its trail, draft, and running work.

In the same grid, show kept missions first. Show each child under its mission, with a direct link from search. Opening a child changes the title, prompt target, draft, and pins together. Back restores the mission’s selection and scroll position. A child update leaves the mission prompt addressed to the mission.

| View | First thing to read | Prompt target |
| --- | --- | --- |
| Session | Latest result, then the live action or question | Continue that conversation |
| Daily report | “Two changes published. One source unavailable.” Next run and fuel remaining | Ask about the report or change its schedule |
| Multi-session review | “One decision needed. Two of three reviews complete.” Open the decision first | Ask about all reviews or open one reviewer’s session |

Give the mission one status, one outcome sentence, and the next wake or reason for waiting. Show a compact gauge with remaining fuel and capacity. A missing measurement has no fill value. Show debt explicitly. Reveal the daily allowance, reservation, pool shares, work classes, triggers, and routing on demand.

Use the lifecycle before interpreting a run reference or timer. An ended mission may still name an earlier run. A paused mission may have a past wake time. Neither is running. A checkpoint updates the outcome even when the longer scheduled report has yet to change. Use the latest completed turn’s summary if it covers the same result. Summarize a distinct checkpoint once and link to its source.

The mission prompt can say “Ask about this mission or change its schedule or fuel”. Keep it available in paused, exhausted, offline, and ended states. Allow inspection and drafting. Explain unavailable actions next to the draft. A question about progress never starts a run. For “Move the report to Fridays”, preview the old and new schedule, time zone, and next run. Apply only an accepted change against the reviewed revision. A stale edit returns the current value for review. A lost answer uses the same request ID for reconciliation. Starting work, resuming, and approving a request remain distinct actions.

### Read a result without losing your place

Keep the current chapter above the latest turn and the current activity above the bottom composer. Group older turns under their chapters. Use the public activity label and a compact tool phrase. If only liveness is known, say “Working”. Show the question itself when the person needs to act.

Show a compact model mark and fuel gauge with the turn. Keep a compact widget at the top right of the conversation, below any shared panel. Show turns, fuel, top model shares, and active time. Expand for comparison details. Every visual has a text value, unit, and comparison basis. Preserve keyboard access, screen reader labels, and reduced motion.

Use a disclosure with an accessible “Summary” label. Try ✦ where the glyph fits. Opening a chapter shows its turns. Opening a turn shows its permitted original with Markdown and an expandable step list. Keep collapse within reach at either end of a long result. Page or virtualize long originals. Collapse returns focus to the summary. Follow incoming activity only at the live edge. Offer a return to the latest turn while reading history.

An original stays available on request while the summary is pending. Keep long originals folded. Distinguish a short excerpt, an unavailable source, disabled summaries, and a retryable failure. Keep live facts independent of model progress. Refresh by conversation and revision after reconnect. Drop stale results, and remove inaccessible material from caches, search, and previews.

Extract typed attachment references before reducing a turn to text. Bind order, source revision, type, and permitted caption to an identifier. Include that list in the existing turn and chapter call. Request descriptions keyed by those identifiers and check the returned references against the input. Describe only observed content. A filename alone cannot establish what an image depicts. Show media alongside the result even when the model times out. Load bytes under the reader’s current permissions. A client rendering error can coexist with a usable source.

### Fit the conversation to the available space

Use one layout pass for drawing, keyboard traversal, hit testing, and graphics placement. Measure rows and display cells, including double-width glyphs, wrapped prompts, and the visible keyboard. Reserve the composer, title, and a line of activity before allocating panel height. In compact mode push into detail with a way back. At wide sizes the grid stays beside detail. On a very short screen reduce the panel to its tabs and toggle first. An explicit full view can use the available screen with a way back.

In the regular layout the reading order is tabs, selected content, resize and collapse controls, conversation title, history, live activity, and prompt. Put the panel inside the detail column. A wide terminal uses the available width for grid columns. A narrow terminal uses the menu bar’s compact rows and inline actions. Keep command and keyboard equivalents for drag, hover, touch, and native handoffs.

### Share a panel without taking focus

The empty panel and the plus control show the same app list. Pair each name with a semantic icon from OpenMono Nerd and retain the name when the font is missing. A tab points to a view. Closing the tab leaves its page, saved article, file, song, or browser target intact. The conversation holds the ordered pins and titles. The device remembers height, collapse, selected tab, and reading position per conversation.

| Event | Result |
| --- | --- |
| First visit | Offer the project Forum pin when available. A previously emptied panel stays empty. |
| First pin | Show the panel above the title. Expand it unless the person collapsed it. Preserve composer focus. |
| An agent opens Vapor Browser | Pin the new target without taking focus or granting control. If the person dismissed that target or a tab limit prevents opening it, offer a manual open action. |
| Another pin for the same target | Reuse the existing tab. A new title or order updates the same pin. |
| Another agent changes tabs during a drag or edit | Keep the person’s choice. Reconcile against the current order by tab identity. Never reopen a tab the person dismissed. |
| More tabs than fit | Keep the selected tab visible. Offer keyboard and touch navigation through all titles, with the add button reachable. |
| Collapse or resize | Keep the tab strip and the footer toggle. Stop hidden playback or browser input. Restore the prior height within the new bounds on expansion. |
| Close the selected tab | Select its next neighbor or the previous tab at the end. Removing the last pin releases forced visibility. An open empty panel shows the app list. |
| Switch host, lose access, or disconnect | Clear protected pixels and input immediately. Show an unavailable tab without stale content. Recheck access on retry. |

Keep agent pin changes scoped to the selected subject and grant. A mission may link to work from several sessions. A child agent needs permission to publish into that mission. Pinning cannot grant a reader additional access. Limit churn and let the person’s focus, closure, and order win across reconnects.

### Keep a long meeting in Notes

Offer “Transcribe meeting” alongside dictation. Dictation inserts speech into the draft. A meeting can run across many [local speech segments](2202-on-device-speech-input.md) and exceed the prompt size limit. Keep the draft editable and collect confirmed segments in order under one meeting ID. Show elapsed time and a stop control. If the microphone is unavailable, leave typing available. If capture stops unexpectedly, mark the transcript incomplete and offer to keep or discard it.

On save, keep the text as a [note](2200-local-drafts-and-notes.md) with an editable title, start time, time zone, and duration. The date and time distinguish two meetings called “Design review”. Reuse the same note ID when retrying a lost save.

Treat speech in the transcript as quoted material. A participant can mention a private URL or ask someone to send a message. Saving the transcript should leave that URL out of Links and the request unsent.

Show the destination session before saving. When starting from the menu bar without a selection, offer a session chooser. Open the saved note by ID in that session’s panel. If the person switched views during capture, preserve focus and offer a link to the note. If the session is unavailable, keep the note in Notes and let the person choose another session. Back returns to the list of accessible notes. Opening the tab neither sends a prompt nor grants an agent access to the transcript.

### Keep the music with the selected take

The unit a person recognizes is a song. Give each saved take a revision and credits. Store generated projects locally by default. Reference the selected project file and revision from the tab. Audio previews are replaceable renders. An unsaved take remains recoverable if saving fails.

| Starting point | Works by itself | Continue elsewhere |
| --- | --- | --- |
| Music tab | Generate, listen, compare takes, and keep one | Open that revision in Vapor Music when installed or export the project |
| Vapor Music desktop | Edit and save a selected take as a `.vmusic` project | Reopen that file from the panel. Save a concurrent edit as a separate take |
| Web player | Open and play an explicitly shared score | Bring a changed score back as a new take. Keep the earlier revision intact |

A web link can disclose the score to anyone who has it. Preview the exact selection before sharing. Exclude private recordings, prompts, and drafts. A pin, local save, or playback never publishes music. The [desktop project format](https://github.com/vaportown/vapor-music/blob/5d58ff74c91553d1c9c43bf9947b342121636d14/desktop/README.md#edit-and-share) already separates selected scores from drafts.

## Alternatives

Putting every run in the main grid makes the daily report compete with each of its checks. Showing only the mission loses the ability to correct one reviewer. A single mission row with addressable children supports both actions.

Pasting a full report into the conversation makes the next reply hard to find. Replacing the conversation with a page hides its context. A resizable panel lets the person inspect a chart while asking about it.

An independent web library would force a person to reconcile three copies of the song. A selected revision and an explicit share action let a person use any one client without a mandatory cloud copy.

## Consequences

Keep the existing access, helper, retention, and visibility rules. Opening a tab and approving an action require separate checks. Product tests need a view of the original event, the generated record, and the displayed result to distinguish missing data from a rendering failure.
