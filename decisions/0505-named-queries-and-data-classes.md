# 0505. Named queries and actions, with a data class per query

## Status

proposed

## Context

Views need data and need to act. Plugin actions are untyped strings today, and plugin pages other than Forum's receive only a page id. The phone reaches the daemon through the Cloud Relay, which forwards by a path allowlist and strips private keys by name. One query route carries every query name in its body, so the allowlist cannot tell queries apart. Some results name host paths, some name the provider login a harness uses, and some carry the text of a session.

## Decision

A view reads data only through named queries with typed arguments, and acts only through named actions with typed arguments. A query comes from the core, from a plugin's declaration that the core record engine runs, or from a plugin worker. Every query has one of four data classes:

- `local`: never served through the relay.
- `owner`: served through the relay only to a device the owner signed in.
- `content`: served through the relay only while the person has turned on relaying of trail content.
- `relayable`: served to every paired device.

The query handler checks the class for every relay caller. Through the relay, results, live changes, and view descriptions are serialized through typed public schemas, so a field outside the schema never leaves the host whatever its name.

An action that a view description names runs only from a person's gesture on a drawn component, and one that spends fuel or starts work first shows a confirmation that the app draws. Other callers of the registry, such as triggers and managers, keep their own rules.

## Alternatives

- SQL or a filter language in the document. An injection and compatibility surface that ties documents to storage.
- The relay's key redaction for results. It misses names inside patch paths and strips innocent keys.
- A path allowlist per query. One route carries every query name.
- Two classes, local and relayable. A provider login's details belong only on the owner's own devices, and session text crosses the relay only by opt-in.
- Gesture rules on every caller of the registry. Triggers and managers act without a person by design.

## Consequences

- A new kind of data needs a new query with a public result schema.
- Agents can list everything a view may read or do.
- The relay link must mark the devices the owner signed in.
