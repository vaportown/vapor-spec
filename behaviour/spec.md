# Spec

vapor-spec is the one place where the suite's names and required behaviour are defined, and every product repository runs a check against a pinned release of it. The check is a deterministic program that links statements to code and evidence; it uses no model and no network.

## One source

The glossary and these statements are the only definitions. Owner input is cited by date and is not published.

spec[spec.source.single]
The glossary and the statements in vapor-spec MUST be the only place where a concept name or a required behaviour is defined.
- status: accepted
- source: owner 2026-12-07
- applies: spec, guides
- evidence: test

spec[spec.source.public-text]
Text published by vapor-spec MUST NOT hold private names, machine paths, or owner input the owner has not released.
- status: proposed
- source: decisions/0801-public-spec-private-input.md
- applies: spec
- evidence: test
- critical: yes

## The spec pin

Each product repository carries a spec pin: the built spec, the compact glossary, and the tool, with the release and digests they came from. In CI the tool runs from the release itself, so a pull request cannot change the check it is held to.

This is the planned form. Today's format, in `FORMAT.md`, pins the built index with the spec commit and one digest, and keeps scan rules and exceptions in the product repository. `FORMAT.md` lists the change, which lands when the owner accepts these statements.

spec[spec.pin.present]
Every product repository MUST carry a spec pin.
- status: proposed
- source: decisions/0802-pin-a-release-and-check-every-change.md
- applies: core, mac, browser, web, trail, forum, ui, guides
- evidence: test

spec[spec.pin.release-tool]
In CI, the check MUST run the tool from the vapor-spec release that the spec pin names, never the copy the pull request carries.
- status: proposed
- source: decisions/0802-pin-a-release-and-check-every-change.md
- applies: core, mac, browser, web, trail, forum, ui, guides
- evidence: test

## The check

The check runs first in the job that always runs, and it gates merges in every repository.

spec[spec.check.required]
In every product repository, a pull request MUST NOT merge unless the check passed on it.
- status: proposed
- source: decisions/0802-pin-a-release-and-check-every-change.md
- applies: core, mac, browser, web, trail, forum, ui, guides
- evidence: test
- critical: yes

spec[spec.check.every-change]
The check MUST run on every pull request, including one that changes only documents.
- status: proposed
- source: decisions/0802-pin-a-release-and-check-every-change.md
- applies: core, mac, browser, web, trail, forum, ui, guides
- evidence: test

spec[spec.check.offline]
The check MUST run with no network and no database, and MUST NOT use a model to decide a pass or a failure.
- status: proposed
- source: decisions/0001-a-small-linker-and-checker.md
- applies: spec
- evidence: test

spec[spec.check.message]
Every failure message of the check MUST name the file, the line, and the fix.
- status: proposed
- source: decisions/0001-a-small-linker-and-checker.md
- applies: spec
- evidence: test

## Derived state

Whether a statement is implemented or verified in a component follows from markers and evidence pointers, never from a field someone edits.

spec[spec.status.derived]
The states implemented and verified MUST be derived by the tool from markers and evidence and MUST NOT be written by hand.
- status: proposed
- source: decisions/0001-a-small-linker-and-checker.md
- applies: spec
- evidence: test

## How Vapor describes itself

[`FIELD.md`](../FIELD.md) states the belief the products are built on. Every place where Vapor describes itself starts from it and claims only what the product does.

spec[spec.describe.from-field]
Each Vapor repository's opening paragraph, the organisation profile, and the site's home page MUST be consistent with the spec's `FIELD.md`.
- status: accepted
- source: owner 2026-12-08
- applies: guides, web, spec
- evidence: none
- note: Checked by review of each change to those texts; the tool cannot judge meaning.

spec[spec.describe.only-shipped]
Each description of a Vapor product MUST describe only what the product does.
- status: proposed
- source: decisions/1307-descriptions-derive-from-field.md
- applies: guides, web, spec
- evidence: none
- note: Checked by review of each change to a description, against the product's code.
