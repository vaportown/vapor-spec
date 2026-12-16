# Drafts, notes, and the terminal composer

A writing holds a prompt or note the person edits in Vapor. These statements cover local storage, sending, recovery, and editing in the terminal.

spec[writing.one-record]
A draft prompt, a sent prompt, and a note MUST use the same record type. Each writing MUST identify its kind as prompt or note.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test

spec[writing.convert.same-record]
Converting an unsent draft to a note or converting a note to a draft in place MUST keep its writing id.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios, tui
- evidence: test

spec[writing.convert.copies-sent]
Keeping a sent prompt as a note or choosing to use a copy of a note as a prompt MUST create a writing that identifies its source. The source MUST keep its content.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test

spec[writing.body.exact]
The stored body MUST preserve the Markdown the person wrote, including leading indentation and a final newline. Pasting text MUST normalize its line endings to line feeds.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[writing.label]
A person MUST be able to set a label of up to 80 characters on a writing before or after a send.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios, tui
- evidence: test

spec[writing.files.in-place]
A writing MUST reference the person’s own attached file in place. Its path MUST stay on the host that holds the file, and a synced attachment MUST omit that path. A separate explicit import MAY create a Vapor file.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios
- evidence: test
- critical: yes

spec[writing.files.other-host]
A host MUST refuse to send a writing with an in-place attachment whose path belongs to another host. The path MUST stay on its owning host.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios
- evidence: test
- critical: yes

spec[writing.send.freezes]
A successful send MUST freeze the writing’s body, kind, and attachments. Changing its label later MUST preserve what was sent.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test

spec[writing.send.draft-only]
Only an unsent prompt draft MAY start a new session. A failed send MUST leave the writing editable as a draft.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test

spec[writing.send.reconcile]
When the outcome of a send is unknown, the client MUST read the writing and its recorded sends before retrying. Any retry MUST reuse the same request id.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[writing.send.once-per-request]
A host MUST start at most one session for a send request id and at most one for a given writing. A retry MUST return the existing send result when one was recorded.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core
- evidence: test, model
- critical: yes

spec[writing.write.person-only]
To create, edit, send, or delete a writing, the daemon MUST require the person’s local credentials or an authenticated request from their paired device. It MUST refuse a request attributed to a session, even for a note the session can read.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core
- evidence: test
- critical: yes

spec[writing.notes.agents-read]
An agent MAY read a note only when the person allows agent reads and the note is visible to agents. Every draft and sent prompt MUST stay hidden from agents.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core
- evidence: test
- critical: yes

spec[writing.events.no-text]
A writing event MUST carry only record ids and states, including the session id for a send. Its fields MUST exclude the body, label, and attachment paths.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core
- evidence: test

spec[writing.history.local]
Checkpoints of earlier writing bodies MUST stay on the device that made them. Restoring a checkpoint MUST create an edit.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core
- evidence: test

spec[writing.delete.recoverable]
A writing moved to Recently deleted MUST remain restorable for 30 days, along with the recordings it holds. With sync enabled, the person MUST be able to restore it from any of their devices.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, mac, ios, tui
- evidence: test

spec[writing.history.setting]
The person MUST be able to choose how long Vapor keeps sent prompts, including keeping none. A shorter retention MUST apply to earlier sent prompts on every device and on the relay.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, web
- evidence: test

spec[writing.sync.no-lost-edit]
When concurrent body edits are merged, all devices MUST retain both edits. Nonoverlapping edits MUST merge into one body. Overlapping edits MUST survive in separate writings.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: core, ios
- evidence: test, model
- critical: yes

spec[compose.editor.round-trip]
Opening, rendering, and serializing an unmodified writing MUST reproduce its Markdown byte for byte.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: mac, ios, tui
- evidence: test
- critical: yes

spec[compose.editor.markup-visible]
The editor MUST show Markdown formatting in place and keep its markup characters visible.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: mac, ios, tui
- evidence: test

spec[compose.chip.inline]
An attachment or mention MUST appear at its place in the text as one chip. Caret movement, deletion, and undo MUST treat it as a unit.
- status: accepted
- source: owner 2026-12-08
- applies: mac, ios, tui
- evidence: test, journey

spec[compose.chip.markdown]
A chip MUST keep its Markdown link in the body. Copying text that includes a chip MUST include the link.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: mac, ios, tui
- evidence: test

spec[compose.paste.long-fenced]
A paste of at least 2,000 bytes or at least 20 lines MUST become a single fenced Markdown block that preserves every backtick in the pasted text. The editor MUST display it folded until the person opens it.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: mac, ios, tui
- evidence: test

spec[compose.terminal.edit]
The terminal composer MUST support editing a body of up to 1 MiB, including cursor and word movement and soft wrapping at the pane width. Enter MUST request a send when the person is editing ordinary text. Alt-Enter, Ctrl-J, and Shift-Enter when reported by the terminal MUST insert a newline.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: tui
- evidence: test, journey

spec[compose.terminal.external]
Ctrl-G in the terminal composer MUST open its Markdown using VISUAL, or EDITOR if VISUAL is unset. The temporary file MUST be readable and writable only by its owner, under Vapor’s state directory, and removed after editing. A successful edit MUST replace the body, and a failed edit MUST preserve the draft.
- status: proposed
- source: decisions/2200-local-drafts-and-notes.md
- applies: tui
- evidence: test, journey

## Recovering work in the editor

spec[compose.draft.recover]
Vapor MUST preserve the current unsent prompt and attachment references across closing the editor and relaunching the app. Clearing or replacing a draft MUST leave a way to recover the prior text without losing newer edits.
- status: proposed
- source: decisions/2201-recovering-the-prompt-being-edited.md
- applies: mac, ios, tui
- evidence: test

spec[compose.dictation.interleaved]
Confirmed speech MUST apply once to the current draft. A later speech callback or a change of model, status, or focus MUST NOT discard an intervening edit or undo.
- status: proposed
- source: decisions/2201-recovering-the-prompt-being-edited.md
- applies: mac, ios
- evidence: test

spec[compose.undo.programmatic]
The composer MUST preserve native undo and redo across programmatic edits. An uninterrupted dictation MUST be undoable as a unit. Touch users MUST be able to undo without an attached keyboard.
- status: proposed
- source: decisions/2201-recovering-the-prompt-being-edited.md
- applies: mac, ios
- evidence: test

spec[compose.send.observed-revision]
Completion of an asynchronous send MUST clear only the draft revision that was submitted. Restoring sent text to the editor MUST NOT send it again.
- status: proposed
- source: decisions/2201-recovering-the-prompt-being-edited.md
- applies: mac, ios, tui
- evidence: test

## On-device speech input

spec[compose.voice.on-device-only]
Speech input MUST transcribe audio strictly on the device on every platform and MUST NOT stream microphone audio to Vapor servers or a third-party cloud recognition service.
- status: proposed
- source: decisions/2202-on-device-speech-input.md
- applies: core, tui, ui, mac, ios
- evidence: test
- critical: yes

spec[compose.voice.privilege-separated]
Where Vapor runs a local speech-recognition model helper, the parent app or terminal MUST own microphone capture and pipe raw audio to a SHA-256-verified worker confined without network or host-filesystem access.
- status: proposed
- source: decisions/2202-on-device-speech-input.md
- applies: core, tui, ui
- evidence: test
- critical: yes

spec[compose.voice.permission-explicit]
Vapor MUST request microphone permission only after the person activates speech input, and denying permission or running without a local engine MUST preserve the draft and normal keyboard input.
- status: proposed
- source: decisions/2202-on-device-speech-input.md
- applies: tui, ui, mac, ios
- evidence: test, journey

## Meeting capture

spec[compose.meeting.separate]
Ordinary dictation MUST edit the draft. Meeting transcription MUST keep confirmed speech separate from the draft across speech segments and MUST NOT send a prompt.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: mac, ios, tui
- evidence: test, journey

spec[writing.meeting.recovery]
Retrying a meeting save after a lost response MUST resolve to the same note. If its destination session is unavailable, Notes MUST keep the saved transcript accessible.
- status: proposed
- source: decisions/2700-conversations-and-apps.md
- applies: core, mac, ios, tui
- evidence: test, journey
