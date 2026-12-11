# 0510. Reopen a selection on the view where the person made it

## Status

proposed

## Context

A person can rename a column in a shipped view and quote a passage from one of its rows. A later release can rename that column, change its binding or remove it. Opening the current row by screen position can show a different session. Even the same shipped revision can have two different personal layouts.

## Decision

Store each personal edit against a shipped revision and a stable component or property identity. An update can replay an independent edit. Identical edits on both sides can converge. A disagreement about a binding or value keeps the last working personal revision active until the person resolves it. The host validates and activates the whole result together. Copying a layout or applying an update cannot carry a grant to read additional records.

A saved selection names the personal view revision, source record and data revision. A repeated item also carries its record key. A text selection can retain a Unicode range, exact text and nearby context under the source's retention rules. A region selection captures the semantic targets under the pointer at the time of selection. Keyboard and assistive selection can produce the same targets.

Resolve the source again under the viewer's current authority. Open the saved revision if its contents remain available. If the source expired, moved ambiguously or became private, identify that condition. A retained citation follows the source's deletion and visibility rules. Dispatch uses a reviewed excerpt and a separate action. Reopening a citation cannot repeat the source action.

## Alternatives

A pixel rectangle can highlight a region within one frame. It loses its target after a resize or scroll. A column label can change in either a personal edit or a release. A full screenshot can expose unrelated or expired content. Keep any authorized visual preview alongside its semantic target.

## Consequences

The same reference can support a comment from a chat view, a personal panel or a Forum figure. Long-lived citations depend on source retention. A client can test replay and update conflicts with synthetic rows before it gains access to any real session data.
