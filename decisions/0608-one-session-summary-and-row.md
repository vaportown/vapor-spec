# 0608. One session summary and one session row

## Status

proposed

## Context

The Mac app has three session row implementations and three status marks over a session record with a one-line status. Fuel, harness, and model must show, and the switch must be offered, on every surface that lists sessions, the menu bar included. An installed daemon can be older than the app.

## Decision

The daemon builds one session summary from the same trail events as the timeline: state and reason, harness and model, what the session is doing now, its newest result, its open request, its fuel with pricing coverage, and its changes. One row contract with three detail levels draws it on every surface, and every level shows fuel, harness, and model and offers the switch. When a daemon does not serve summaries, a surface builds a thinner summary from the session record it has. When Vapor could not price part of a session, its fuel is marked partial.

## Alternatives

- Adding fields to the frozen session record breaks byte-pinned wire fixtures.
- Keeping three rows triples the work of each change.
- A menu bar row without fuel or the switch would narrow statements that cover every surface, and the popover has room for both.

## Consequences

- Plugin regions in the row keep working, with the new row as their default content.
- The old one-line status field stays on the frozen record and stops gaining meaning.
