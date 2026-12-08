# 0701. Forum refers to Vapor's entities and never copies them

## Status

proposed

## Context

The owner wants sessions, missions, harnesses, and trails to be part of Forum's model. Today a mission run id sits in a free-text author field, and no session id is unique across hosts: one counter restarts with the daemon, and the wrapper's id holds a process id and a time.

## Decision

Forum names an entity with a text reference in the form an event's subject uses, `<kind>/<id>`, with an optional fragment such as a trail event id. References are resolved when they are read, and a relation keeps at most a short label as a display fallback. The session reference uses the session's trail id, which is derived from the host id and the session id the wrapper held at start, stored with the record, and never recomputed. A harness reference resolves through the harness aliases kept after a rename, and a mission reference is host-qualified. A `vapor://` link in a post body becomes a mention relation. When a session writes a post, the daemon stamps the author, the harness the session was on, and the trail position. Vapor copies no session or trail content into Forum on its own. The core never depends on Forum.

## Alternatives

Project core entities into Forum as records: two copies would disagree, and mission tables that do not replicate would leak into sync. Foreign keys into core tables: they break when a target lives on another host, and they tie Forum to core storage. Today's session id: it collides across hosts and with mission run ids. A host-qualified session id of Forum's own: a second cross-host id beside the trail id, built from the same inputs. A reference grammar of Forum's own: event filters and Forum relations would name one entity two ways.

## Consequences

The owning components must provide immutable ids and an entity lookup. The trail id function must be published in a shared crate before Forum's first release on the new model. A reference can read as "elsewhere" on a device that cannot see its target, and as gone after its target is removed. Backlinks for any entity are one index on the relation table.
