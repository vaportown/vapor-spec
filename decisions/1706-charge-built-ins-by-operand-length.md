# 1706. Charge built-ins by operand length

## Status

proposed

## Context

The program engine checks its limits at polls that come after a fixed number of its own steps, however long each step takes. One call of a built-in over a long string or array is one step, so it could run for seconds between two polls. Some operations cannot be wrapped at all, such as comparing two very long strings.

## Decision

- The program language now charges each built-in whose work grows with an operand's length for that work. A call too long for what the step has left ends at the step limit before the built-in does the work, with the same outcome as any step limit. The charges are part of the language, so a change to them needs a new language id, and only the current id is accepted.
- The language has no arbitrary-precision integers: their arithmetic runs natively for minutes between two polls. Saving a program whose source holds such a literal will be refused.
- The JSON writer refuses an array of property names as its replacer; a function replacer does the same job and is charged as it runs.
- For operations the charges cannot reach, the worker's wall-clock bound is the only bound. A step that bound ends is recorded as such, retried a fixed number of times, and then its mission pauses with a Decision. It never loops.

## Alternatives

- Relying on the heap limit: very long strings take little memory, so it does not bound their cost.
- Rewriting the JSON writer with property-name replacers in charged code: a large reimplementation for a form a function replacer already covers.

## Consequences

- The worker that runs programs records a wall-clock end as its own kind of outcome, retries it, and pauses the mission. That worker, and the save-time check for big integer literals, are not built yet.
