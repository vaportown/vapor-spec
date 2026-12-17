# 1115. Find a session by subject or time

## Status

proposed

## Context

A person returning to work may remember the subject or when they last saw a result. Several sessions can share a project and similar titles. A finished turn may be the one the person most needs to read.

## Decision

Within the [open sessions](1606-one-list-with-sections.md), place related work together. Offer a view by last activity. Both arrangements leave missions, pins, and positions the person chose in place. Neither rewrites the [saved order](1101-grid-stable-order.md) or rearranges the archive.

Keep the same order when only a session’s state changes. Two devices can use different views of the same sessions. They agree on pins and [manual positions](1102-rank-by-fractional-keys.md) even when the other cells differ.

Keep a visual cue for each session independent of its title, state, and position. Follow the same session on the same host when the grid changes shape. On smaller cells, move the project, model, and fuel into the reader. Keep the latest permitted summary in the grid, with live activity on a separate line. Opening the reader shows the latest permitted result without starting work. While someone reads an earlier chapter, preserve their place and offer a way back to the latest result.

Use permitted information on the device. When grouping by subject is unavailable, keep a stable order and the time view. Losing access removes the affected text and any grouping that would reveal it.

When a turn finishes, show the result in place. When the session itself ends, keep its pin or show it in the main grid’s Recent section, newest first. Let people load older results from available history.

Remove a session from the main grid when the person archives it or deliberately closes it in Rex. If it has a pane, wait for the owning host to confirm closure. A lost connection leaves the cell in place. Follow the [stop and archive rules](1113-stop-before-archive.md) for work in progress. If the grid offers a way to set work aside, keep that choice reversible and leave requests visible.

## Alternatives

Time order helps find a new result but can separate two related conversations. Grouping by project alone keeps unrelated work together in a large repository. Requiring a filter makes the person name the group before they can see it.

## Consequences

Compare the [same windows of work](../fixtures/session-grid/README.md) in each layout. Check which session opens after an update, including when a similar title occupies the old position. A successful replay demonstrates navigation on that sample. It cannot establish how quickly a person recognizes their own work.
