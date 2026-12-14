# 0802. Pin a spec commit in each repository and check every change against it

## Status

proposed

## Context

Checks must run offline on a laptop and in every CI image the repositories use, using only the Python standard library. Because `.spec/` sits inside each product repository, a pull request could otherwise alter `.spec/index.json` without moving the lock, raise retired-name counts, or add silent exclusions. At the same time, storing every product repository's file-path scan rules and reasoned exceptions centrally inside `vapor-spec` would require cross-repository spec commits whenever a product renames or reorganizes local files.

## Decision

Each product repository carries a commit-pinned spec configuration in `.spec/`: `.spec/index.json` (a byte-exact copy of `index.json` built at one `vapor-spec` commit), `.spec/lock.json` (`commit`, UTC `date`, and `sha256` of `.spec/index.json`), `.spec/repo.json` (the repository's declared components, scan rules, reasoned exceptions, and evidence pointers), and `.spec/ledger.json` (retired-name ceilings that may only fall and protected verified statements).

In CI (through the `vaportown/vapor-spec` composite action and `tool/ci-check.sh`), the step reads `commit` from `.spec/lock.json`, fetches that exact commit from `vapor-spec`, compares `.spec/index.json` byte-for-byte against that commit's `index.json`, and runs `vapor-spec check --diff-base` using `tool/vapor_spec` from that spec commit rather than any copy carried by the pull request (`spec.pin.commit-tool+2`). Scan rules and reasoned exceptions remain in each product repository's `.spec/repo.json` (`naming.rename.exception-home` is retired), where `check --diff-base` audits every added exclusion, narrowed include list, removed verification, or new exception name-and-path pair on pull requests. With `--diff-base`, a recorded ledger count may never rise, and changing `.spec/index.json` under the same spec commit fails Gate 1.

The check runs on every pull request (including documentation-only changes) in the job that always runs, inside the required `Required` check.

## Alternatives

- **Trust the pinned copy.** Any pull request could replace it.
- **Store every product repository's scan rules and exceptions only inside the released index.** Forces a two-repository dance for local path reorganizations when `check --diff-base` already flags every `.spec/repo.json` scope or exception change in the product pull request.
- **Restrict the pin folder with a ruleset or code owners.** Path rules and code-owner reviews depend on plan and visibility settings, and the owner reviews no pull requests.
- **A separate workflow with its own required check.** The org rule is one `Required` check per repository.

## Consequences

- CI verifies the pinned `.spec/index.json` bytes and runs `tool/vapor_spec` from the locked `vapor-spec` commit without checking binary `.pyz` archives into every product repository.
- `FORMAT.md` documents the shipped `.spec/lock.json` (`commit`, `date`, `sha256`) and `.spec/repo.json` workflow directly, and `naming.rename.exception-home` is retired.
- An edit to a product repository's workflow step or `.spec/repo.json` exceptions remains a small, readable diff surfaced in code review and by `check --diff-base`.
