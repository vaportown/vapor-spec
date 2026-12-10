# 1613. Typed prompts refuse what is not text

## Status

proposed

## Context

Vapor types text into a running harness's terminal as if the person typed it: a handoff prompt, an inbox message, and the sentence that continues a session after a switch. The harness reads typed text as keys. A character it reads as a key rather than as text would act on the session, and a character that changes how a line is shown makes what the person sees differ from what the agent reads. Some of this text comes from outside, such as a copy of earlier screen output carried across a switch.

## Decision

- A typed prompt is joined into one line first, and a carriage return alone counts as a line break, so no line break reaches the harness as the key that submits a turn.
- A prompt that still holds a control character other than a tab, a character that reorders, reshapes, or hides a span of text (a bidirectional embedding, override, or isolate, a deprecated format control, or an interlinear annotation), or a line or paragraph separator is refused as a whole, and nothing of it is typed. Vapor refuses rather than strips, so a caller that forgets to clean text fails visibly instead of typing something else.
- A tab is typed as one space outside a bracketed paste, where a harness would read it as the Tab key.
- Single directional marks, the soft hyphen, zero-width joiners, variation selectors, and the byte order mark are allowed, because ordinary text in several scripts needs them.
- Tag characters are invisible, so they are allowed only in the three subdivision flags that Unicode recommends for general use.
- A typed line has a fixed length limit.
- Text copied from a screen goes into a prompt only inside a quoted block that marks it as data. Inside that block, zero-width characters and tag characters outside the three flags are replaced. Text the person or Vapor wrote keeps its zero-width characters, which several scripts and emoji sequences need.
- Each caller records a refusal with its reason where it already records failures: a handoff as the session's needs-you error, an inbox message with the outcome refused, and the continuing sentence as a hold.

## Alternatives

- Removing the characters and typing the rest: the agent would receive text other than what was meant, and nothing would show it.
- Escaping the characters: the harness would receive text that differs from what the person wrote.

## Consequences

- A prompt with a refused character never reaches the harness, and the person sees why.
