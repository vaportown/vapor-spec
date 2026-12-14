# 1706. Charge built-ins by operand length

## Status

proposed

## Context

The program engine checks its limits at polls that come after a fixed number of its own steps, however long each step takes. One call of a built-in over a long string or array is one step. Some work cannot be charged by the step limit at all.

## Decision

- The program language charges each built-in whose work grows with an operand's length for that work. A call too long for what the step has left ends at the step limit before the built-in does the work, or, where only its result shows the work, just after it, with the same outcome as any step limit. The charges are part of the language, so a change to them needs a new language id: saving a new or edited program accepts only the current language id, while load and replay map persisted legacy `js2/*` language ids onto the current QuickJS-NG engine for replay validation and cutover (`program.language.one-id+2`).
- The language has no arbitrary-precision integers, because their cost cannot be charged. Its globals hold no constructor for them and no typed array of them, and saving a program whose source holds such a literal is refused.
- The JSON writer refuses an array of property names as its replacer; a function replacer does the same job and is charged as it runs.
- For work the step limit cannot charge, the worker's wall-clock stop is its bound. A step that stop ends is recorded as such, retried a fixed number of times, and then its mission pauses with a Decision. It never loops.

## Alternatives

- Relying on the heap limit: long operands can take little memory, so it does not bound their cost.
- Rewriting the JSON writer with property-name replacers in charged code: a large reimplementation for a form a function replacer already covers.

## Consequences

- Not built yet: the worker that runs programs, with its record of a wall-clock stop, its retries, and the pause; the language-id checks at save, load, and replay; and the save-time refusal of arbitrary-precision literals.
