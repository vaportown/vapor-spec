# 1606. One list with stable sections

## Status

proposed

## Context

Missions and sessions are shown in one list. Cells must not jump when their state changes.

## Decision

One list on every surface groups kept missions, pinned rows, open rows, and ended rows; a change of state never moves a row except when it ends. While a mission is waiting for fuel or at its parallel-session limit, matching rule firings enter `mission_mailbox` in `state = 'held'` (coalescing by key with per-rule age expiry; decision 1807) rather than dropping at trigger match time, and its row stays in place while showing its computed state word. Pins, order, archive, and the person's title are kept per mission subject, read from the session's subject while the mission is drawn as that session. The composer sends a prompt as a new session, a new mission, or into an existing mission. A new list command shows the merged list, and the earlier sessions command keeps its output and JSON shape for scripts. The phone may edit settings and rules as data and never runs, writes, or edits a program.

## Alternatives

- One undivided list sorted by activity: cells would move with state.
- Change the sessions command: breaks scripts that parse it.

## Consequences

- A busy kept mission is found in its section, and its state word tells.
