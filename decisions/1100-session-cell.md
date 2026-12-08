# 1100. A session cell with four fixed-size densities

## Status

proposed

## Context

The owner wants many running sessions visible at once in the Mac app's main window. Decision 0608 gives one session row with three detail levels, and those levels are built for lists: a row is one line wide and grows to fit its text. A grid of hundreds of sessions needs a different shape, and Vapor's interface rules forbid a data update from causing a layout pass.

## Decision

A new `session-cell` component draws one session as a rectangle in a grid. It has four densities (`list`, `compact`, `standard`, and `large`), and every cell in a density has one fixed size. Because no cell measures its text, the grid lays out lazily from a small index of sessions alone. It fetches a cell's contents only for the cells near the visible area, through one subscription whose set of ids changes as the person scrolls.

## Alternatives

- A fourth detail level of the session row. A row's layout is one line wide and does not fit a rectangle.
- Cells that size to their text. Every update would measure the text again, and the grid would reflow, breaking the rule that data updates never cause a layout pass.
- One subscription per cell. A window would hold hundreds of subscriptions.

## Consequences

- Text that does not fit truncates with an ellipsis. The full text moves to the tooltip, the session panel, and the accessibility label.
- The grid's cost grows with the index, about 100 bytes per session, so 2,000 sessions take about 200 KB before any cell contents load.
- Density is a preference kept on the device (decision 1112).
