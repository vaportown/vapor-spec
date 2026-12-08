# 0911. Derived text is stored by default

## Status

proposed

## Context

By default Vapor keeps no text derived from a prompt (decision 0102). The owner's features need summaries, titles, and needs-you items on every view and every device, and computing them each time they are read would cost a model call per view. Session data falls into three classes: facts (links, projects, models, prices, fuel, and counts, never sentence text), derived text (summaries, ask lines, titles, needs-you items, and error signatures), and content (the session's own words).

## Decision

Vapor stores derived text by default, in one file of its own beside the trail index. Quotes are kept as references into content and resolve only on a host that has the content. Every model-written string is scrubbed of secrets before it is written. Each digest and each title carries a revision number that rises when it is remade.

One setting, `trail.derived`, turns this off. It is one setting for the person, not per device, and it syncs. Turning it off stops helper calls for summaries and titles, deletes the file, and removes derived text from the search index (decision 1200). Every device and the relay delete their copies, and a device that was offline applies the change when it next syncs, before it shows anything.

Final summaries, titles, and needs-you items sync to the person's other devices encrypted, as rows owned by the host that wrote them, with the revision number as their fence. They are not synced as content. Mid-turn summaries and the activity line are live frames and never become records.

## Alternatives

- Compute on read. It costs a model call each time a view opens.
- Store derived text only when the person turns on content retention. Summaries would be off for almost everyone.

## Consequences

- The default of decision 0102 changes: Vapor keeps derived text by default, and the public wording about what Vapor stores changes with it.
- The public wording says that Vapor sends each finished answer, with the prompt that led to it, to a small model on one of the person's own harnesses, with recognizable secrets removed first.
- Error signatures (decision 1014) live in the same file and go with it.
