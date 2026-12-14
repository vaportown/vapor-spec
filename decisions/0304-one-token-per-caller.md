# 0304. Each caller of a mission route proves itself with its own token

## Status

proposed

## Context

Before this change the wrapper and the agent inside a mission session shared one capability file. If the fuel reading, the stop request, and manager decisions used that credential, a working session could report low fuel, cancel its own stop, or post a manager decision.

## Decision

Mission routes use the daemon's shared caller model and add no credential family of their own. The agent's session token may report, note, ask, and query whether it must stop. The wrapper's token, issued before the client starts and held only in wrapper memory, serves the control channel that delivers a stop. A manager turn is invoked directly by the daemon as a tool-free helper call and receives no bearer token on standard input or in its environment; the daemon reads and validates the helper's structured output directly and refuses any manager decision sent from a working session. Every Decision answer or effect synthesized from a manager turn preserves `Origin::Manager` in the mission kernel and is never elevated to `Origin::Kernel`, because `Origin::Kernel` bypasses `who_may_issue` and `GrantSet::permits`. The fuel reading comes from the daemon's own meter rather than any caller, and the stop request lives in daemon state.

## Alternatives

- Passing a wrapper or manager bearer token to the helper model on standard input. That places a live daemon credential inside the model process's input channel.
- Elevating daemon-parsed manager decisions to `Origin::Kernel`. That skips caller and `GrantSet::permits` checks on manager-requested effects.
- A wrapper secret in an environment variable or a file. Any process running as the same OS user can read it.
- A stop file in the session's folder. The session can delete it.
- Fuel readings posted by the wrapper. That adds another writable input to the fuel stop.

## Consequences

A session can still disable its own request hook, which loses only the earliest stop: the stop at the end of the turn and the interrupt at the ceiling come from the wrapper. A session that edits its client's own transcript files can mislead the meter, as it would mislead the final fuel figure. Stopping fuel budgets depend on the daemon computing a running fuel figure for each session.
