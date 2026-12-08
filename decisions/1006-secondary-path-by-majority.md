# 1006. The secondary path is the folder with a majority of changed files

## Status

proposed

## Context

Beside a session's project, surfaces show the part of the repository the session worked in, as in `vapor/src/lib`. The owner proposed the parent folder of most of the changed files. The rule must work on every client and in repositories of any layout.

## Decision

The secondary path is the deepest folder that holds more than half of the distinct files changed inside the main project (decision 1005). Changed files are those edited by tools, plus the files of pull requests the session created or pushed to when the forge was asked (decision 1003). Paths are relative to the repository root, and the result is capped at four segments.

When a package manifest (`Cargo.toml`, `package.json`, `go.mod`, and similar) sits at or above that folder, the deepest such package is reported beside the path with its name.

Vapor counts files, not lines, because one client records no diff and another reports changes by position. A file count means the same on every client.

A session that changed `crates/store/src/links.rs`, `crates/store/src/facts.rs`, and `docs/trail.md` has the secondary path `crates/store` and that crate as its package.

## Alternatives

- The longest common prefix. One stray file at the root, such as a changelog line, collapses it to the root.
- The package alone. Many repositories declare no package.

## Consequences

- Two folders that each hold a majority must be nested, so the deepest one is unique and needs no tie-break.
- A session whose work is spread with no majority has no secondary path.
- Package names come from the workspace probe's trail event, so they stay known after the checkout is gone.
