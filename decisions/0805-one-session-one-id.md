# 0805. One session, one id

## Status

proposed

## Context

The owner defined a session as a conversation with a harness that can switch between harnesses. Today the word has several meanings in code, and the daemon's record of a session has a second id space: the daemon mints one id when it dispatches a session, and the wrapper mints another without calling the daemon. Trail ids are derived from the session id the wrapper holds at spawn, even when the daemon is down, and agents inside a session read the session id from the environment.

## Decision

A session's one id is the id its wrapper holds at spawn. A dispatched wrapper takes the record's id. A wrapper a person starts by hand mints its own id with no call to the daemon, and the daemon adopts the session under it. Vapor exports `VAPOR_SESSION_ID` as the sole session-identity environment variable inside every started session (dropping legacy `VAPOR_AGENT_SESSION_ID`), set to the id Vapor's interfaces show for that session. The daemon keeps a mapping from older ids, so any id it is shown resolves to the session and its trail. Every other kind of session always carries a qualifier: native session, Rex session, or sign-in session.

## Alternatives

- **Keep two ids under two names on the new wire.** The collision the rename exists to remove.
- **Use the daemon's record id for every session.** A hand-started session would need the daemon before it could start.
- **A new environment variable for the record id.** A third name for one id.

## Consequences

- One release changes the value form of the session id variable for dispatched sessions, and its release notes say so.
- The trail id input stays the id at spawn before and after the change, and stored trail ids are never recomputed.
