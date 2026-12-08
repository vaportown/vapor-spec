# 0101. A trail is an index plus decoding on read

## Status

proposed

## Context

A trail serves rendering, fuel, context handoff, export, and analysis. Session content exists in the clients' own files, which are many times larger than an index of them. Vapor Trail promises in public that it keeps no prompt text by default. Clients change their file formats between releases, and readers need references that stay valid when the decoding improves.

## Decision

The daemon stores an index: segments, lanes, turns, usage, tool names and statuses, and the trail events Vapor writes. Every other trail event is decoded from the client's file on each read by an adapter, the only code that knows that client's format. Adapters keep text verbatim, never invent a time, a model, a count, or a result, keep a record they do not know as an unknown trail event, and skip and count a malformed record without stopping.

A trail event decoded from a native record takes its id from a hash of the client, the native session id, and the record's position, so it is the same on every decode and every machine. Order within a lane follows the native records, never the clock. Cursors are opaque and carry a decode epoch: after an adapter revision changes how old records decode, an older cursor gets a reset signal, while event ids stay valid. A kind outside the core set is written `x.<namespace>.<name>`, and the daemon accepts it only under the caller's own namespace. Stores and forwarders keep kinds, fields, and values they do not know. The exported file is the trail's self-contained form and imports with the same ids.

## Alternatives

- Store every trail event with its content. It breaks the public promise, multiplies storage, and freezes each trail event at the adapter revision that wrote it.
- Store every trail event without content. The store grows to the size of the existing index again, each adapter revision replays every file, and there is still nothing to render.
- Number trail events densely at ingestion. Paging is ordinary SQL, but the numbers change on every re-decode or pin old decodes forever.
- When content retention is on, copy normalized trail events. They would be frozen at one revision, so a retained trail and a live one would decode differently. Retention copies native records instead.

## Consequences

Reads depend on the client's files or on retention. Old trails improve when an adapter improves. There is no total order across lanes beyond the trail events that start and end a lane. Analysis that needs every trail event runs as a scan through the adapters, not as SQL.
