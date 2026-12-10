# 1609. Session records leave their host blank

## Status

proposed

## Context

Sync sends each change to a session record to vapor.town and to the person's other devices. The record holds the prompt, the folder, the project, a headline, the text of a question that needs the person, and the names of the terminal session, window, and block that show it. Those are the person's words and paths, and other devices do not need them to show the session. Released apps decode the record and fail when a field they read is missing. A host that receives its own record back through sync must not lose its real values to a copy that is blank.

## Decision

- Every change to a session record leaves the device with those fields empty, and a title that no person pinned is sent as one constant neutral title. The outgoing copy is blanked when the change is queued and again when it is sent, so changes queued by older builds and records this device writes for another host leave blank too. The fields are left out, not encrypted.
- Every field a released app reads stays in the record, so released apps keep decoding it.
- The device's own copy and its search index keep the real values.
- A host keeps these fields of its own records against any incoming copy, whatever its stamp. From an incoming copy it takes only a title a person pinned that is not the neutral title, and an unpin. A record it ran and deleted keeps them when another device writes it again. The rest of the merge applies as before.
- Other devices take the blank values.

This covers sync only. The link that lets a person's own devices reach each other through the relay still carries session records in transit.

## Alternatives

- Encrypting the fields end to end: every device would need the person's key before it could show a session, and released apps could not read the result.
- Leaving the fields out of the record: released apps would fail to decode it.
- Letting the newest stamp win for a host's own record: the first blank copy to arrive would erase the host's prompt and folder.

## Consequences

- On another host's sessions, the apps lose the prompt, the folder line, re-dispatch text, the project group, prompt and title matches in search, and the question text. They remain on the host that ran the session.
- Facets are sent as they are, so a facet that names a repository still leaves the device.
