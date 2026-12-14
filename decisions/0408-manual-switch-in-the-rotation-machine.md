# 0408. A manual switch is an input to the rotation machine, delivered by a stored command

## Status

proposed

## Context

Automatic rotation at a usage limit already moves a session across providers through a modelled protocol, whose invariant forbids stopping the original client unless it is still limited and has produced nothing new. A manual switch needs the same staging and commit, but the original is not limited, and stopping a client mid-turn would cut the turn. The wrapper that runs a session has no inbound channel today, so nothing can tell it to switch.

## Decision

- The rotation machine gains a voluntary switch input. A voluntary switch commits only when the original client is idle and has produced nothing since the switch began. The invariant gains a second case for it, and the formal model, the trace validator, and the simulator change together.
- A manual switch waits for the end of a turn unless the person asks to interrupt it. When it cannot finish, the session stays on its harness, Vapor shows why, and the session does not enter needs you.
- A same-harness model change forks the native session where the client can, which keeps full context.
- Commands reach every running wrapped session, whether standalone or in a mission, through one ordered, durable wrapper inbox (`session.commands.durable+2`) that orders all `Vapor:` notices, rotations, manual switches, fuel stops, and inline answers. The wrapper reads commands with a long poll, verifies an active lease and an idle prompt screen before typing, and reports the result; every typed inbox payload is validated under decision 1613 (`typed-prompt.refuse-control`), refusing messages containing control characters or spoofed `Vapor:` prefixes as a whole rather than stripping characters or prefixes. A request id makes a repeated request safe, and a pending switch expires.
- When switching an exclusive-slot harness (decision 0002), the rotation machine models atomic `ExclusiveSlotState::Switching` with a 30-second watchdog, checks `active_leases == {this_session}` before stopping the original client, and recovers from any post-stop switch failure or restart by continuing or pausing the session.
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
