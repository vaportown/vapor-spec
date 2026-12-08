# 0304. Each caller of a mission route proves itself with its own token

## Status

proposed

## Context

Before this change the wrapper and the agent inside a mission session shared one capability file. If the fuel reading, the stop request, and manager decisions used that credential, a working session could report low fuel, cancel its own stop, or post a manager decision.

## Decision

Mission routes use the daemon's shared token model and add no kind of their own. The agent's session token may only report, note, ask, and ask whether it must stop. The wrapper's token, returned before the client starts and held only in the wrapper's memory, serves the control channel that carries a stop. A manager turn's helper receives its own wrapper token on standard input, and only that token is accepted for a decision. The fuel reading comes from the daemon's own meter and from no caller, and the stop request lives in daemon state.

## Alternatives

- A wrapper secret in an environment variable or a file. Any process of the same user can read it.
- A stop file in the session's folder. The session can delete it.
- Fuel readings posted by the wrapper. That is one more writable input to the stop.
- Mission credentials beside the shared token model. Two token models in one daemon.

## Consequences

A session can still disable its own request hook, which loses only the earliest stop: the stop at the end of the turn and the interrupt at the ceiling come from the wrapper. A session that edits its client's own transcript files can mislead the meter, as it would mislead the final fuel figure. Stopping fuel budgets depend on the daemon computing a running fuel figure for each session.
