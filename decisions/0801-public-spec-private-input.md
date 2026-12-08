# 0801. A public spec that cites private owner input by date

## Status

proposed

## Context

Every Vapor repository is public, and each one will carry a pinned copy of the built spec, so the spec is published whatever its own repository's visibility. The owner's verbatim input names private projects. The owner also names concepts on purpose, while agents need names for new things too.

## Decision

vapor-spec is public and holds no owner input. Verbatim input is kept in a private companion repository, one dated file per input, never edited. The public repository lists each input's date, digest, and length, and `source: owner DATE` resolves against that list. The list of private words also lives in the private repository, whose CI checks the public text on every change, and no release is cut while a listed word appears.

A term is `ruled` only when its source is a dated owner input. Every other term is `proposed`, is never counted by the name check, and is listed for the owner until the owner rules.

## Alternatives

- **A private spec with a public subset.** Two indexes and a filter that must never leak.
- **Salted digests of private words in public CI.** A dictionary pass recovers short words when the salt is public.
- **A keyed digest with a CI secret.** A pull request from a fork cannot read the secret, so the check could not run there.
- **Let an agent rule a term after an independent review.** Faster, and it takes naming out of the owner's hands.

## Consequences

- Proposed plans are readable by anyone, marked as proposed.
- The owner can release an input later by publishing its text, and its digest already matches.
- Proposed names can wait a while for a ruling. They are listed, never enforced.
