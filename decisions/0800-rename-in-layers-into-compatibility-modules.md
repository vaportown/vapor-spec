# 0800. Rename in layers, with old names confined to compatibility modules

## Status

proposed

## Context

The owner retired two names on 2026-12-07, and they occur thousands of times across the product repositories. Wire JSON is pinned byte for byte by fixtures, released hosts are replayed in CI, plugins and scripts embed old command forms, and stored identifiers carry old words in their values. Open pull requests touch the same vocabulary. The name check excepts uses by path, so where old names may live decides whether a repository's count can reach zero.

## Decision

A rename lands in seven layers, in this order: the org's style guides, interface copy and documents, command names with the old names kept as aliases, new wire names beside the frozen formats, plugin and environment names, storage, and internal identifiers. Each layer ends with a lower ledger count, and the ledger may hold a target count and date for each layer.

A retired name that must stay lives in one of two places per repository. A compatibility module holds Vapor's own old words for frozen wire formats, stored formats, aliases, and plugin names. A native module holds a client's own words, such as its flags, folders, and screen text. The repository's exceptions are those paths, kept senses with a named reason, and historical records such as released changelogs and decision records. Stored identifier values never change.

## Alternatives

- **One rename pull request per repository.** It would conflict with every open branch and could not keep frozen bytes.
- **Rename only what people read, and keep old identifiers.** The owner asked for a thorough rename, and a split vocabulary is how the two retired names drifted apart in the first place.
- **Rename wire types in place with serialization aliases.** The retired word would stay in every wire type, and whole busy files would need exceptions.
- **An allow-list per occurrence, or a line marker for a kept sense.** Thousands of entries that rot, and a pull request could add a marker to lower its own count.
- **A check that enforces the layer order.** No tool can tell from one repository which layer another has finished.

## Consequences

- For some weeks the code says one word and the interface another. The ledger, its targets, and the status matrix make that state visible and temporary.
- Each repository restructures once so that its frozen formats and native readers sit in their own modules. After that, the count outside those places can reach zero, and retiring a frozen format later means deleting its folder.
