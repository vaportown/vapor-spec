# 2201. Recover the prompt being edited

## Status

proposed

## Context

Confirmed dictation can arrive after the person has typed more words. A dispatch can finish after the person has started another prompt. Closing a sheet, relaunching the app, or refreshing a model selector can also replace the editor.

## Decision

The device owns the current unsent draft and its local editing history. Preserve exact text and references to attachments. Persist the current draft at edits and flush pending writes at lifecycle transitions. Restore it to the composer after a relaunch. A connection or model update preserves the person's draft and selection. Paired devices keep drafts private to the pairing. A failure to save calls for a visible recovery action.

A confirmed speech segment extends the latest draft once. A repeated callback has no effect. An edit or undo made after the segment arrived takes precedence. Finishing dictation never reconstructs the draft from an earlier prefix. The editor groups uninterrupted dictated changes for undo and preserves earlier typing history. A manual edit between speech segments starts another undo group. The mobile text editor offers undo and redo without requiring a physical keyboard.

A send captures a writing and its revision. Acknowledgement can consume that revision only. On uncertainty, reconcile the submitted request. Preserve the current writing separately. Undo after a send restores an editable copy and never submits another request. Intentional clearing leaves a recoverable checkpoint. Recovering while another draft is present preserves both. Recording retention and the person's settings for sent-prompt history continue to govern their respective stores.

## Alternatives

Rebuilding the text from the prefix captured at microphone start discards later edits. Closing a sheet unconditionally on acknowledgement can hide text entered while a send was pending. Keeping audio as draft recovery data would record more than the editor needs.

## Consequences

Verify with typed Unicode and Markdown, repeated speech callbacks, a failed send, a late success, a relaunch, a pairing change, and undo after a programmatic change. Use synthetic text for automated checks.
