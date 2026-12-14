# 1306. Sharing to the web Forum is a copy

## Status

superseded by 1313

## Context

Private text must not become public by mistake, and no agent may post publicly.

## Decision

Sharing copies one local post through a preview that shows exactly what will be public, and only the person's send in that preview posts it. References to things in the Field become plain labels in the copy. No daemon route, command, trigger action, or plugin capability reaches the web Forum, and Vapor Browser does not submit a web Forum post from a tab an agent drives without the person's gesture. Because an agent can drive a browser profile that is signed in to vapor.town, the web Forum takes a post only with a passkey assertion, with user verification, made for that post. Wherever a web Forum view is drawn, a band the content cannot cover says that it is public.

## Alternatives

- A switch that makes a local space public. One click would publish a whole thread.
- A live link from the public post to the local one. Later local edits would leak.

## Consequences

- A public post never updates from its local source.
- The local post keeps a relation to the copy, so the person can find it.
