# 1113. Stop a working session before archiving it

## Status

proposed

## Context

A person can archive a session from another device. Between selecting the cell and receiving the host's reply, the session can resume work or move to another Rex pane.

## Decision

Archive alone leaves a working session visible and offers Stop or Stop and Archive. A session that resumed work since the person selected it gets the same treatment.

Stop interrupts the provider and leaves the session open. Stop and Archive requests Stop and waits for the owning host to confirm that work has stopped. Only then can the host close the selected session's Rex pane.

The host checks which session owns the pane when it acts. A delayed reply about the old pane cannot close or archive its successor. If the host is unavailable, the stop fails, or the pane has another owner, the app keeps the cell visible.

After closure, the app records the archive time on the existing marks record. A finished session with no remaining pane can move to the archive immediately. Unanswered needs-you notifications that were opened before the session was stopped and archived remain visible until the person resolves or dismisses them (`session.archive.still-notifies+2`). Unarchive restores the session's position in the live grid without starting work, whereas resuming an archived session with a new prompt unarchives it to the live grid and starts a new turn (`session.archive.person-turn-returns+2`); background sync or metadata updates never unarchive it.

## Alternatives

Marking the session as archived immediately would hide a failed stop or close. Deleting the session would remove the record needed to restore its place.

## Consequences

The archive preserves the session's history and the person's chosen order. An app connected to a host that cannot confirm closure reports that the archive could not finish.
