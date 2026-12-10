# 1103. Archive is a flag, not a deletion

## Status

superseded by 1113

## Context

Today the app's Dismiss removes a session from the daemon's list of sessions, and nothing brings it back. A person needs a place to list archived sessions and restore them.

## Decision

Archive is a timestamp on the session's marks record (decision 1102). It hides the session from the live grid. It never ends the session and never deletes anything. A working session keeps working while archived, and its needs-you records still reach the menu bar and notifications.

An archive button in the toolbar switches the grid to archived sessions and missions, where Unarchive returns a cell to its old place. A session also leaves the archive when the person starts a new turn in it, from Vapor, Rex, or the terminal. Agent activity alone never brings it back.

Dismiss leaves the app's menus. It stays a CLI verb with today's meaning.

## Alternatives

- Reuse Dismiss and keep a copy for restore. Deletion and restore would race across the person's devices.
- Archive by ending the session. The person would lose running work.

## Consequences

- Archived records accumulate. Each is small, so no retention rule is needed now.
- Whether a cell shows as archived is computed from the rows alone, so every device agrees.
