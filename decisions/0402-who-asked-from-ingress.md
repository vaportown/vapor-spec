# 0402. Who asked is derived from how a request arrived

## Status

proposed

## Context

Some choices need a person: an offer that bills beyond the plan, or a move to a more costly model set. The daemon's loopback listener accepts requests without a token by default, so an agent inside a session can call every local route a person can. A field in the request body that says who asked proves nothing. Sessions get a session token from the daemon, and the CLI sends it whenever it is set.

## Decision

The daemon sets who asked, `person`, `agent`, or `vapor`, from the path a request arrived by:

- **Person.** An action from the Mac app, the menu bar, or Vapor Browser that the app drew a confirmation for; a request through the relay from the signed-in user's app; or the CLI on the Unix socket, attached to a terminal, from a process outside every session's process tree.
- **Agent.** Any request that carries a session token, the CLI from inside a session, any request on the loopback TCP listener, and any request from a plugin.
- **Vapor.** The daemon itself: a rotation at a usage limit, a mission continuation, or a grader call.

An offer that bills beyond the plan, and a change that allows one, need a person. An agent's switch cannot move to a more costly model set than the session's last routing decision chose. A mission's limits bind every switch of its sessions, whoever asked. Every routing decision and switch records who asked.

## Alternatives

- **Trust a field in the request.** Any agent can set it.
- **A token for each person on every request.** A new credential to manage for one rule.
- **Refuse every switch from inside a session.** It blocks agents from using fuel and routing data to move their own work, which the owner expects.

## Consequences

- The daemon reads peer process ids on the Unix socket and walks process parents, as a fallback for a client that cleared its environment.
- A request on loopback TCP always counts as an agent's. A person who wants a costlier offer from inside an agent's terminal pane uses the app or their own terminal.
