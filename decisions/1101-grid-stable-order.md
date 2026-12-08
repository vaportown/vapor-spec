# 1101. Cells keep their places in the grid

## Status

proposed

## Context

Today's session lists group by state, so a row moves whenever its session's state changes. In a grid of many running sessions, a person finds a session by where it sits. If cells jump each time a session starts working or stops to ask a question, the person loses their place, and any order they set by dragging is overwritten.

## Decision

A cell moves only when the person moves it, or once when its session ends. The grid shows pinned sessions first, then sessions that are still open in the person's order, then ended sessions by recency. A new session enters first among the open ones.

A change of state changes the cell's mark, text, and rim, never its place. Needs you shows as a coloured rim and a mark on the cell, a count in the toolbar that filters the grid to those cells when clicked, and the menu bar badge. The arrangements By state and By project stay available as views that sort without writing any order.

## Alternatives

- Group by state, as today. Needs you rises to the top, but every change of state reshuffles the grid and overwrites a dragged order.
- Manual order with no automatic move at all. Ended sessions would crowd the running ones.

## Consequences

- A person may miss a cell that needs them when it sits outside the visible area. The toolbar count, the menu bar, and notifications (decision 0206) cover that case.
- The owner is asked to confirm this order.
