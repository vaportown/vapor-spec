# 1612. Session facets leave by an allow-list

## Status

proposed

## Context

Session records already leave a device with the person's words and paths blank (decision 1609), but their facets were sent as they were. The landing facet names the repository, links to the pull request, and carries free-text detail, and a plugin may write anything into a facet of its own. Until session records are sealed end to end, the readable facets are sent blank: the landing's repository, link, and detail, and every facet a plugin wrote. Ids, counters, and session art stay. Facets now travel both inside the session record and as session facet rows.

## Decision

- An allow-list, not a list of fields to blank. Only built-in namespaces whose values are ids, counters, states, times, a class, a version, a colour, a glyph, or a digest leave as they are. Every other namespace leaves as an empty value with its key kept, so released apps still decode it. This covers every plugin-written namespace and any built-in namespace added later without a decision.
- Typed fields within the two mixed namespaces. The landing sends only its number, phase, check counts, and merge flags, each only with its known type, with its repository, link, and detail blank. Session art sends only its icon digest, a short fallback glyph, and its accent colour. An unknown field, or a known field with the wrong type, is dropped.
- Both carriers. The rule applies to the facets inside a session record and to each session facet row.
- Both sides. The relay applies the same rule on arrival, whatever a client sends. The client and the relay read one shared set of cases, and each side has a test that fails when its code and those cases differ.
- The origin keeps its own. A landing for the same pull request that arrives with a blank repository, link, or detail never replaces the values on the host that ran the session.
- Older queues. Records and rows that an older build queued readable are rewritten once when the store opens.

What still leaves readable is listed in the sync statements, and no prompt text is among it. The link between a person's own devices through the relay still carries whole records in transit.

## Alternatives

- Blank every facet: other devices would lose the session art and the pull request's number and checks, which carry no person's words.
- Leave facets as they are: the repository name and the landing's detail would leave every device.
- A list of fields to blank: a new field or a new plugin would leave readable until someone noticed.

## Consequences

- Other devices lose the repository chip and the pull request link for sessions from another computer.
- A built-in namespace added later leaves blank until a decision adds it to the allow-list.
