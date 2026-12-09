# 1703. Program output is refused, never rewritten

## Status

proposed

## Context

The engine's own JSON writer silently turns some values into empty objects, drops keys, and calls program code while writing.

## Decision

The prelude writes the output itself and refuses anything plain JSON cannot carry exactly, with a path and a message. Nothing is converted, dropped, or rewritten. A program's error or limit aborts its step without committing state or effects and is shown with its kind, location, and a sentence saying how to fix it.

## Alternatives

- The engine's writer with a replacer: silent data loss and program code during writing.

## Consequences

- A model that returns a value JSON cannot carry gets a clear error at its first dry run.
