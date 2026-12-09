# 1702. Deterministic limits, and backstops outside the engine

## Status

proposed

## Context

Limits that read the clock turn load into nondeterminism: a busy computer would make an honest step fail.

## Decision

The limits that decide a step's outcome count the engine's own work (interrupt polls) and requested memory, so the same program, input, and engine build give the same outcome on a busy or an idle machine. Time limits are only a backstop, reported as their own kind. They are not the bound on CPU: the daemon ends the worker at a deadline and the operating system limits its CPU, and each such end counts with the program's crashes. Length-proportional built-ins are charged by operand length. The stack limit is not exact across builds: a program can observe its recursion depth, which differs by build and kind of computer. After any limit, the outcome is decided from the limit; program code may run until the engine's next poll while it unwinds, but it cannot change the outcome or the output.

## Alternatives

- Thread-CPU limits inside the engine: a busy computer turns honest steps into failures.
- A patched engine in which every limit is final: removes the two observables above, but means vendoring the engine binding and reviewing a patch at every upgrade; not carried in the first version, and revisited if another engine change is needed, upstream offers a final overflow, a real program depends on depth, or it is asked for.

## Consequences

- A limit hit is reproducible by replay on the same build.
