# 1701. Programs act only through effects

## Status

proposed

## Context

A program must not be a way around grants, the journal, or the Decision.

## Decision

A program defines one step function from state, entry, and context to a JSON object with a new state and a list of effects, and reaches anything outside itself only by returning effects, which the daemon checks against grants and carries out. Vapor gives a program no function that performs input, output, or a call into the host, and refuses an effect whose command name does not appear as a literal in the program's source.

## Alternatives

- Host functions for convenience reads: each one is a hole in purity and in confinement.

## Consequences

- A program that needs data receives it in its entry or state.
