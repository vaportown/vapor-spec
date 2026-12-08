# 0102. Session content stays in the client's files by default

## Status

proposed

## Context

The owner wants rich rendering, agent analysis of past sessions, and a dataset for routing and estimates. Vapor Trail's public wording says it keeps no prompt text by default, which holds for its index and not for the whole suite: dispatched prompts, a history excerpt, and switch handoff files keep text today. Clients delete their own files after a while, so content read only from them does not last. The relay matches its allowlist on the path without the query string, so a query parameter cannot carry a content rule through it.

## Decision

One setting with three levels: `reference` (the default), `messages`, and `full`. At `reference`, Vapor keeps no prompt, answer, reasoning, tool input, tool output, or text derived from a prompt, and reads content from the client's files when someone opens a session. Retention is turned on by the person, for the machine or for one trail, lives in one separate file, never syncs, and one command deletes it while usage, fuel, and routing decisions stay.

The relay enforces content rules itself on trail routes: it allows only metadata routes, forces metadata-only pages, and strips content keys from responses unless the person has turned content relay on. File locations never leave the machine. Content that leaves the machine has secrets redacted by default. A file written to carry context for a switch is deleted after the new harness's first turn, or within a day. The public wording becomes one paragraph that scopes the promise to Vapor Trail and names every other place on the machine that keeps text.

## Alternatives

- Retain content by default. The richest product, and it breaks a public promise.
- Never retain content. The promise holds, and analysis of anything older than the client's own retention becomes impossible.
- Retain prompts and final answers by default, as today's opt-in does. Still a broken promise, and too little to render a session.
- Gate content with a query parameter only. The relay ignores query strings when it matches its allowlist, so the gate would not hold.

## Consequences

A person who wants a lasting dataset turns retention on. Surfaces need an "expired" state for sessions whose files are gone. The site, the README, the skill, and the docs change wording in one step, before Vapor writes any routing decision.
