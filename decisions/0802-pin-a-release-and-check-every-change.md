# 0802. Pin a release in each repository and check every change against it

## Status

proposed

## Context

Checks must run offline on a laptop and in every CI image the repositories use, including a Swift container with Python and little else. The spec pin, the ledger, and the tool sit in the product repository, so a pull request can change them, and nobody can review a diff of a packaged tool. The org treats an immutable GitHub Release as the canonical artifact. Some repositories skip their checks for documents-only changes, and two have no required check at all.

## Decision

Each product repository carries a spec pin: the built index, a compact glossary, and the tool as one reproducible zipapp, with the release tag and their digests in a lock file. In CI, a step before the check downloads the three files from the release the lock names and runs the downloaded tool, and the check fails when a pinned copy differs from the release. Scan rules and exceptions are recorded in vapor-spec and reach a product repository only inside the released index. With a diff base, a stored count may rise only when the same change moves the pin to a release that newly retires that name, and the pin only moves forward.

The check runs first in the job that always runs in each repository, inside the required check. A repository without a required check gains one and its ruleset before its pin counts as enforced.

## Alternatives

- **Trust the pinned copy.** Any pull request could replace it.
- **Restrict the pin folder with a ruleset or code owners.** Path rules and code-owner reviews depend on plan and visibility settings, and the owner reviews no pull requests.
- **Check out vapor-spec in CI, use a submodule, or install from a package registry.** The first gives local runs nothing, the suite uses no submodules, and a registry adds an install step to every CI image.
- **A separate workflow with its own required check, or a reusable workflow.** The org rule is one required check, and the step is two lines.

## Consequences

- CI needs one download step and a token that can read public releases.
- Each tool version adds about 100 KB to each repository's history.
- `FORMAT.md` and the tool describe today's form: a pin of the built index with the spec commit and one digest, and scan rules and exceptions in each product repository's `.spec/repo.json`. This decision changes both, and `FORMAT.md` lists the change as planned until the owner accepts it.
- An edit to the workflow step itself remains possible. It is a readable diff, and the scheduled run on each main branch with the release tool reports any count above the ledger.
