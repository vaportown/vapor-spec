# 1113. Stop a working session before archiving it

## Status

proposed

## Context

A person can archive a session from another device. Between selecting the cell and receiving the host's reply, the session can resume work or move to another Rex pane.

## Decision

The owning host requests the provider's Stop action for a working session. It waits for the provider to report that work has stopped before closing the selected session's Rex pane. Sending Stop alone leaves the cell visible.

The host checks which session owns the pane when it acts. A delayed reply about the old pane cannot close or archive its successor. If the host is unavailable, the stop fails, or the pane has another owner, the app keeps the cell visible.

After closure, the app records the archive time on the existing marks record. A finished session with no remaining pane can move to the archive immediately. Unarchive restores its position in the grid. Opening a new running session requires a separate action.

## Alternatives

Marking the session as archived immediately would hide a failed stop or close. Deleting the session would remove the record needed to restore its place.

## Consequences

The archive preserves the session's history and the person's chosen order. An app connected to a host that cannot confirm closure reports that the archive could not finish.
