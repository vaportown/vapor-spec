# 2000. Connections keep credentials from sessions

## Status

proposed

## Context

The owner approved a credential broker so that a session never holds a secret. Today a session can read any credential in its environment, repeat it into a transcript or a commit, or be told by injected text to send it elsewhere. Vapor runs sessions as the same user as the person's credential stores, so it can keep a credential out of the agent's view and its own records, but cannot stop a program from reading the person's store.

## Decision

- A connection is stored on one computer with its hosts and how it authenticates, added and changed only by the person at that computer, never shown again, never synced, and never named in a field the relay can read.
- A session uses it only within a grant the person bound to that computer's connection, naming hosts, methods, and way of use. No definition holds such a grant unless the person wrote it, a mission cannot widen its own, and a client program uses a connection only through a session it runs. GET and HEAD are offered by default.
- A brokered request goes only to exact hosts, with the host and credential headers set by Vapor, no redirect to another host, and no proxy from the environment. It is an outside effect and is never resent after an unknown outcome without the person.
- A tool's credential helper is offered only where the launch replaces the tool's helper list.
- Vapor's daemon alone holds the value for redaction, and replaces the value and its common encodings in everything it writes, summarises, syncs, or returns to a session. A record of a use holds no value, path, headers, or bodies.

Two questions wait for the owner:
- Whether Vapor offers delivery into a session's environment at all. The recommendation is to build it last and keep it off for every connection until the person turns it on.
- Whether launches the person did not start themselves stop inheriting a value once the person adds it to a connection, including today's triggers. The recommendation is yes, with the screen showing which launches lose it.

## Alternatives

- An intercepting proxy for every request: wider reach, but it needs a trusted certificate and sees every request.
- Giving the session the value in its environment by default: the agent would hold the secret, which the broker exists to prevent.

## Consequences

- A program the agent runs can still read files the person keeps, such as a tool's own credential file, and Vapor's public text says so.
