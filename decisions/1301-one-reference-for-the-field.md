# 1301. One reference for everything in a Field

## Status

proposed

## Context

Event subjects, Forum references, and `vapor://` links in Markdown already share the form `<kind>/<id>`, without a glossary entry. A person and their agents need one way to name anything in a Field. A reference kind spelled `field` would now collide with the Field itself.

## Decision

The reference is the one address for every kind of thing in a Field: `<kind>/<id>`, with an optional `#` and fragment, written `vapor://<kind>/<id>` inside Markdown. No reference kind is spelled `field`. The spec lists the kinds that exist in the products today, and a new kind is added by the change that specifies the thing it names, not reserved ahead of it.

## Alternatives

- A URL with a host part, such as `vapor://<host>/<kind>/<id>`. Ids that need a host already carry it, so a second form adds nothing.
- A global table of ids. It would be a second store of every record.
- Reserving kind names for things not yet specified. A reserved name binds a design that does not exist yet, and the change that specifies the thing can add its kind with the same review.

## Consequences

- An agent learns one rule: every thing in a Field is `<kind>/<id>`, and every verb takes one.
- Every new kind costs one line in the change that adds it.
