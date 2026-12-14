# 2300. Saved addresses and reading material

## Status

proposed

## Context

The same paper or video can have several addresses. A prompt can also contain a log, an account link, or a link that confirms an action as soon as someone opens it. A list of reading material needs both a stable identity for each item and rules about which links belong in it.

## Decision

Use the same web address parser for finding a candidate, comparing item keys, and checking a destination before fetching. Compare ordinary addresses after removing tracking fields. Keep meaningful query fields in their original order. Preserve a fragment that routes to an application's page. Use a provider's work id when the saved address itself identifies the work on its provider.

Apply capture rules to the original address and the place where it appeared. Consider only sent prompts and saved notes written by the person; never auto-capture links from unsent drafts (`library.capture.prompt-links+2`). Each captured item inherits `min(visibility, mission_scope)` from the source prompt or note so mission-scoped or agent-hidden writings never widen visibility through capture. Check for code, logs, private destinations, account links, access keys, actions, and forge objects before offering a candidate. Count each item once per writing. When a writing contains more than five candidates, show the count and let the person choose.

Keep the saved address as the item's identity across redirects. Treat a page's claims about other addresses as untrusted metadata. An identity match by itself grants no permission to fetch a URL, share a record, or change someone else's item.

## Alternatives

Keeping every tracking parameter would give each campaign its own copy of a page. Removing all query fields would merge distinct articles and videos. Fetching links to discover whether they are safe would carry out some of the actions the capture rules are meant to prevent.

## Consequences

Two ways of linking to the same work can produce one item. Some links that the person intends to keep will require an explicit save. Explicitly saving a link that grants access or performs an action leaves fetching for a separate gesture. Keep an agent's pending items isolated until the person keeps them. Network checks, authorization to fetch, and the final connection still need to be handled by the fetcher.
