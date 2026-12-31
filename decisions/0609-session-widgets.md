# 0609. Five session widgets, one query each

## Status

superseded by 0513

## Context

The owner wants a Field with "a bunch of widgets" to dig into a session and names no widget kinds. The shared catalog holds components with contracts and fixtures, and each Field widget binds to one named query.

## Decision

Five session widgets, each bound to one named query: the timeline, the session summary, open requests, changes, and fuel. They use catalog ids from the shared catalog, so "trail" names only the record and never a widget. The timeline declares that it scales a snapshot during a live resize and lays out once at the end.

## Alternatives

- One session widget with a mode switch hides its query behind a property and cannot state sizes per mode.
- A widget per item kind multiplies contracts with little use.

## Consequences

- The changes widget and its query are new.
- A Field can mix session widgets with mission and fuel widgets from the same catalog.
