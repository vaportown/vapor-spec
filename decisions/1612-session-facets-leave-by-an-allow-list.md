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
- The origin keeps its own. On the host that ran the session, a facet that arrives as the blanked form of that host's own value never replaces it, and a landing for the same pull request that arrives with a blank repository, link, or detail never replaces that host's values for them.
- Older queues. Records and rows that an older build queued readable are rewritten once when the store opens.

A synced session record still carries, readable: a title a person pinned, and whether the title is pinned; the provider, model, and tier; the provider login's id; the state, the kind of attention, and when it began; the record's times; the host, session, and task ids and its origin; the native conversation id and the login id recorded with it and with a resume; when a session was found lost; the trigger, firing, and action ids, the cause event number, and the depth of a trigger's session; mission ids, run ids, and the work class; the routing class; the settings hash and which layer set each key; the session art's icon digest, fallback glyph, accent colour, and icon image; the landing's number, phase, check counts, and merge flags; the name of every facet namespace, including one a plugin wrote, whose content leaves blank while its name does not; and each field's sync stamp, which names the device that wrote it. No prompt text is among them. A namespace that passes leaves whole, with no check of the fields inside it. The link between a person's own devices through the relay still carries whole records in transit.

## Alternatives

- Blank every facet: other devices would lose the session art and the pull request's number and checks, which carry no person's words.
- Leave facets as they are: the repository name and the landing's detail would leave every device.
- A list of fields to blank: a new field or a new plugin would leave readable until someone noticed.

## Consequences

- Other devices lose the repository chip and the pull request link for sessions from another computer.
- A built-in namespace added later leaves blank until a decision adds it to the allow-list.
