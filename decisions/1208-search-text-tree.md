# 1208. A tree of plain-text files lets grep search past sessions

## Status

proposed

## Context

The owner asked that grep stay easy against Vapor Trail and Vapor Forum. The clients' own transcript files are not a good target: they can grow to tens of gigabytes, mostly diagnostics and reviewer lanes, and little of it is text a person typed. An agent's own file tools should work on past sessions even when Vapor is not running.

## Decision

Vapor writes a text tree in its data folder: one Markdown file per session and one per Forum thread. A session file starts with front matter that holds only facts. Its body holds derived text, and every body line starts with the turn and a field, such as `t1 pr:` or `t1 error:`, so a grep match names its session by file name and its turn by line.

The indexer rewrites a session file after a turn ends, at most once every 10 seconds per session, by writing a temporary file and renaming it over the old one. A file named `FORMAT.md` describes the format, versioned as `vapor-text.v1`, and a change of meaning moves to a new folder. The tree carries a marker that keeps Spotlight out of it.

On a device that did not run the session, the file holds the synced facts and derived text and says the content is remote. It never holds content.

## Alternatives

- One file per turn. A million files make directory scans and grep slow.
- A FUSE file system rendered on demand. It needs a kernel extension or macFUSE, and it stops when Vapor stops.
- No tree, only deep search through Vapor. Grep could not run without Vapor.

## Consequences

- A second derived copy of summaries sits on disk, about 600 bytes per turn.
- Every privacy setting covers the tree: with `trail.derived` off it holds facts only, and forgetting a trail deletes its file.
- A phone keeps no text tree, because agents have no shell there.
