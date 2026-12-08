# 0602. Client text conventions travel as dialect data

## Status

proposed

## Context

Clients differ in their prose conventions. One writes math as `\(...\)`, another as `$...$`, and a dollar sign is also currency. Each client has its own link schemes, and all of them mix three ways of writing a file reference: a Markdown link to a path, a `file://` URL, and a path in a code span. Renderers that branch on the client put that knowledge in every surface and tie each new client to a release of every surface.

## Decision

Adapters decode native records into trail events and declare each client's dialect: its math delimiters, link schemes, directives, and the format of text a person types. The trail records the dialect on each segment, and it travels with the timeline to the Markdown core, which applies it. The core has a generic dialect for text with no client. The file-reference classifier is the same for every client, and turns all three forms into one file link. A `vapor://` link reads as a reference in the form `<kind>/<id>`, the same form event subjects and Forum relations use. A check in CI rejects provider and client names in the core and the renderers.

## Alternatives

- A switch on the provider inside each renderer puts client knowledge in five places.
- Adapters that rewrite prose into one Markdown form would have to parse Markdown, would lose the original text, and would freeze today's parser into stored trail events.
- A table of dialects keyed by client inside the timeline builder breaks the name check.

## Consequences

- A new client needs an adapter and a dialect, and no release of any surface.
- An older surface draws a new client's text correctly.
- The dialect shape is a compatibility surface and grows only by optional fields.
