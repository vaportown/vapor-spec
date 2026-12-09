# 1207. Session data comes in three classes: facts, derived text, and content

## Status

proposed

## Context

Vapor Trail promises that by default it keeps no copy of what a person or an agent wrote in a session (decision 0102). Vapor now writes short titles and summaries of turns (decision 0911), and search needs text to find anything. Without a shared vocabulary, each part of Vapor would describe stored text differently.

## Decision

Every piece of session data belongs to one of three classes.

- **Facts** are always kept: project ids, project-relative paths, forge references, link addresses with query strings and fragments removed, model family, harness, host, times, fuel, and status. Facts never hold sentence text.
- **Derived text** is kept by default: titles, session and turn summaries, needs-you item questions, and error signatures (decision 1014). One setting, `trail.derived`, turns it off. That setting belongs to the person, not to a device, and it syncs. Turning it off stops summary calls and deletes derived text on every device and on the relay, and a device that was offline applies it before it shows anything.
- **Content** is the session's own words: prompts and answers. It is kept only when the person turns retention on, and it never syncs.

Deep search reads content from the client's files at query time and stores nothing. The public privacy wording on `https://vapor.town/privacy` gains one paragraph that names derived text: a short title and summary of each turn, plus facts, kept on the person's devices and sealed so the relay cannot read them, with one setting that turns summaries off and deletes them.

## Alternatives

- Store summaries only when retention is on. Search would find facts only, for almost everyone.
- Index content by default. It breaks the promise of decision 0102.
- Keep error signatures only with retention on. Asking whether an error was seen before would fail by default.

## Consequences

- The public wording changes in the same release as the first stored summary.
- A person can keep facts and drop all text.
- The search index, its vectors, and the text tree follow the class of the text they hold and are deleted with it.
