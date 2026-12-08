# 0408. A manual switch is an input to the rotation machine, delivered by a stored command

## Status

proposed

## Context

Automatic rotation at a usage limit already moves a session across providers through a modelled protocol, whose invariant forbids stopping the original client unless it is still limited and has produced nothing new. A manual switch needs the same staging and commit, but the original is not limited, and stopping a client mid-turn would cut the turn. The wrapper that runs a session has no inbound channel today, so nothing can tell it to switch.

## Decision

- The rotation machine gains a voluntary switch input. A voluntary switch commits only when the original client is idle and has produced nothing since the switch began. The invariant gains a second case for it, and the formal model, the trace validator, and the simulator change together.
- A manual switch waits for the end of a turn unless the person asks to interrupt it. When it cannot finish, the session stays on its harness, Vapor shows why, and the session does not enter needs you.
- A same-harness model change forks the native session where the client can, which keeps full context.
- Commands reach a running session through a queue of stored commands that the wrapper reads with a long poll and answers with a result. A request id makes a repeated request safe, and a pending switch expires.
- A session whose wrapper did not declare the command channel is refused at once, and nothing is stored for it.

## Alternatives

- **A second mechanism that stops and restarts the client.** It loses the properties the model proves.
- **Typing the client's own model command into the terminal.** Brittle pickers, and no path across harnesses.
- **A flag file polled at the idle prompt.** Not durable across a daemon restart, and it cannot report a result.
- **A socket per session.** A second listener, and no path through the relay.

## Consequences

- One more thread per wrapper.
- Sessions started before the command channel cannot be switched by hand.
- The same queue later carries fuel stops, prompts sent from a composer, and interrupts.
