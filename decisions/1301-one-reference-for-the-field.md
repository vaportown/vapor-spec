# 1301. One reference for everything in a Field

## Status

proposed

## Context

Event subjects in the daemon's log use the form `<kind>/<id>`, and the spec's Forum references and `vapor://` links in Markdown are specified in the same form, without a glossary entry. An event names a session by its host's session id, and Forum names it by its trail id. A person and their agents need one way to name anything in a Field. A reference kind spelled `field` would now collide with the Field itself.

## Decision

Every kind of thing in a Field has one reference: `<kind>/<id>`, then an optional `#<fragment>` for a part or a revision. A host is not part of a reference; a search document id appends `@<host>` to name the host its row came from. Forum relations, search results, and `vapor://` links name a thing by its reference. No reference kind is spelled `field`. `behaviour/fields.md` holds the one list of kinds, including those the products write today, and Vapor writes no kind outside it. A new kind is added by the change that specifies the thing it names, not reserved ahead of it.

## Alternatives

- A URL with a host part first, such as `vapor://<host>/<kind>/<id>`. A host is needed only for some things, so it goes last and is optional.
- A global table of ids. It would be a second store of every record.
- Reserving kind names for things not yet specified. A reserved name binds a design that does not exist yet, and the change that specifies the thing can add its kind with the same review.

## Consequences

- An agent learns one rule: every thing in a Field is `<kind>/<id>`, and every verb takes one.
- Every new kind costs one line in the change that adds it.
