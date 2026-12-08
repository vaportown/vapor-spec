# 0205. Local requests need a token, and no web page gets in

## Status

proposed

## Context

The daemon listens on a loopback port and authenticates only when started with a token option. Any web page the person opens can reach a loopback port, and with DNS rebinding it can read the answers. The new routes start sessions, run commands, answer permission requests, and grant plugin permissions. The released event route of version 1 accepts any pool event from any local caller, and released wrappers report session lifecycle through it.

## Decision

Every new route refuses a request that carries an `Origin` header, a `Sec-Fetch-Site` other than `none`, or a `Host` that does not name the loopback address and the daemon's port, and every `POST` must be `application/json`, which forces a preflight that no route grants. Every route that changes state also needs one of four tokens:

- The person's local token, written at start to a file only the person's user can read.
- A wrapper token, returned to Vapor's wrapper on its first report and held in its memory.
- A session token, which the wrapper exports to the agent in the session.
- A plugin token, given to one plugin at start.

What a request may do comes from its token, never from a value the caller supplies. A session token cannot answer a notification, and when the session belongs to a mission, a trigger it writes can only wake that mission and must carry an expiry and a fire limit. The wrapper moves to a report route that requires its wrapper token. The version 1 route stays open, its events are marked `legacy`, and triggers ignore that mark unless they name it.

## Alternatives

- Close the version 1 route. It breaks released wrappers on a newer daemon.
- Require the token option on every route. It breaks released apps and plugins that call version 1 without one.
- Trust the session id in the environment. Any caller can set it.
- Serve the new routes on a Unix socket only. The apps and the relay already use HTTP, and a socket alone does not separate the person from an agent running as the same user.

## Consequences

A web page cannot reach any new route. An agent on the normal path is scoped by its session token, and every write it makes is attributed to its session. An agent that deliberately reads the person's token file acts as the person, as it already can by running commands as that user; the design states this limit instead of claiming more. Relayed calls reach the daemon over its own relay connection, and the daemon tests each one against the relay allowlist and the pairing.
