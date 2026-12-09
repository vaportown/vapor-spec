# 1704. One confined worker per mission

## Status

proposed

## Context

The engine is C. Confinement by the operating system is the boundary, and it must be enforced, not assumed.

## Decision

Programs run only in a separate worker process that the operating system confines to computing, verified from outside the worker before it receives any input; the engine runs on a person's programs nowhere else. Where confinement cannot be applied in full, no program runs, and nothing a setting, a definition, or a mission does can change that; programs are off on Windows and on Linux kernels older than 6.2. A production worker serves one mission and one purpose for its whole life; checks, dry runs, fixtures, and replays use their own workers. A program that crashes its worker is disabled for its own mission only, with a Decision. Each release passes a corpus of hostile programs under the shipped confinement on every platform where programs run.

## Alternatives

- Running programs in the daemon: an engine loop that cannot be interrupted would stall every mission, and user code would sit beside the store and tokens.
- A worker per step: a confined spawn costs far more than the step.
- A worker shared across missions: an engine bug would become reading and forging across missions.
- A host-wide breaker for crashes: one program could disable programs for every mission.

## Consequences

- A program step costs a process round trip; missions with rules only pay nothing.
