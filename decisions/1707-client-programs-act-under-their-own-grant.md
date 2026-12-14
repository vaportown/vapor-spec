# 1707. Client programs act under their own grant

## Status

proposed

## Context

The owner wants a typed client library so a person's own program can drive missions, and approved an MCP surface generated from the command catalogue under the same grant, and short-lived tokens from a secret shown once and stored as a hash. The glossary already uses "client" for the agent program a harness runs, so the new thing is called a client program.

## Decision

- A client program acts under one grant, given only by a command the person types on that computer, and checked on every request instead of the person's authority. Its commands come from a closed allow-list, person-only acts are refused, and `timer.set@1` arms a one-shot timer only (recurring schedules live exclusively on declarative `MissionSchedule` entries).
- It starts sessions no wider than its grant and never wider than reviewed. It never steers or interrupts a session; its prompts wait for the turn's end.
- Its secret is shown once and stored as a hash, and it exchanges the secret for short-lived tokens. A session it prompts or continues has a recorded mode no wider than reviewed, its starts default to ask, and fuel is counted per client program. The person can see and revoke each client program.
- Admission is idempotent per issuer and request id. The library never resends a command whose outcome is unknown, and a subscription resumes from its cursor and reports gaps.
- Vapor never waits on a client program, and one that stops leaves its work running.
- The library connects only to the local daemon, is generated from catalogue fixtures the kernel tests, and is never linked into a program Vapor ships. The MCP surface is generated from the same catalogue and acts under the client program's grant, or as the session it runs in.

## Alternatives

- Letting a client program act with the person's authority: any program on the computer could do what the person can.
- A deny-list of commands: a new command would be open to client programs until someone remembered to deny it.

## Consequences

- The library's name, where it lives, and its licence are questions for the owner, and nothing is published before they are answered.
