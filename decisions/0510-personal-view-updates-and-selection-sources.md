# 0510. Reopen a selection on the view where the person made it

## Status

proposed

## Context

A person can rename a column in a shipped view and quote a passage from one of its rows. A later release can rename that column, change its binding or remove it. Opening the current row by screen position can show a different session. Even the same shipped revision can have two different personal layouts.

## Decision

Store each personal edit and v2 `.vpkg` contributor proposal as a `0502` typed-operation batch against a shipped revision (`structural_view_rev`) and stable component or property identities (preserving `vapor-app-proposal-v1` `edits` intact for `vapor-app-v1`). An update can replay an independent edit. Identical edits on both sides converge. A disagreement about a binding or value keeps the last working personal revision active until the person resolves it. Each local writer (`vapord` or `vapor-app-core`) validates and activates the whole result together. Copying a layout or applying an update cannot carry a grant to read additional records.

A saved selection receipt binds its digest strictly to `(view_id, structural_view_rev)` and each selected target tuple `(canonical Field reference, string record_rev, element_id, bound_field_path, optional quote)` (`ui.selection.semantic-targets+2`). Sibling table rows, row ordering, viewport scroll bounds, and mutable column labels stay out of the receipt digest so selections survive sorting, scrolling, and column renames. A repeated item carries its canonical Field reference and opaque string `record_rev` (supporting integer generations, HLC stamps, and content hashes uniformly). For any session target, the host resolves the session to `trail/<id>` (with optional `#<event id>`) and refuses to issue a portable Field citation until `trail/<id>` is known (`ui.selection.exact-source+2`); while only a host-local `session/<id>` or `wrapper-session/<id>` exists, the selection stays transient in the open view. A lasso captures the semantic targets at the time of selection, and keyboard and assistive selection produce the same targets.

A text selection declares its coordinate system. A client can capture Unicode code-point offsets in the rendered string. A Markdown source range uses UTF-8 bytes at the exact source revision. A renderer can offer a source link when it can map the selected spans through formatting, redaction and normalization without ambiguity. Otherwise it can offer a quote of the visible text when the source permits retention.

Resolve the source again under the viewer's current authority. A hidden source and an unknown source give an agent or plugin the same response, including search counts and labels. A person who separately has access to retention or movement information can see it. A saved quote, its index entries, and cached copies inherit the source's restrictions. Saving a citation cannot make a private passage visible to an agent or another device. If no permitted store can retain the passage under those restrictions, keep the selection transient. The person reviews the recipient and the permitted excerpt before dispatch. Reopening a citation cannot repeat the source action.

## Alternatives

A pixel rectangle can highlight a region within one frame. It loses its target after a resize or scroll. A column label can change in either a personal edit or a release. A full screenshot can expose unrelated or expired content. Keep any authorized visual preview alongside its semantic target.

## Consequences

The same reference can support a comment from a chat view, a personal panel or a Forum figure. Long-lived citations depend on source retention. A client can test replay and update conflicts with synthetic rows before it gains access to any real session data.
