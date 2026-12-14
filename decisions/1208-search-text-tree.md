# 1208. A tree of plain-text files lets grep search past sessions

## Status

proposed

## Context

Grep must stay usable against Vapor Trail and Vapor Forum. The clients' own transcript files are a poor target: they grow large with diagnostics and reviewer lanes, and little of them is text a person typed. An agent's own file tools should work on past sessions even when Vapor is not running.

At the same time, plain files on disk cannot enforce per-caller mission grants, shared-space membership revocations, or witness-lineage checks at read time. Writing mission-scoped blackboards, shared spaces, Field memory claims, prompt drafts, or newly registered connection secrets into the grep tree would bypass daemon access checks whenever any local session runs `grep` or `rg`.

## Decision

Vapor writes a text tree in an owner-only `0700` directory inside its data folder (`0600` files): one Markdown file per eligible session and one per eligible personal Forum thread. The text tree holds **strictly personal, unscoped (`mission_scope == None`), globally agent-visible records**. Hidden records, mission-scoped blackboard records (decision 1805), shared spaces (decision 1311), Field memory `observation` and `claim` records (decision 1309), prompt drafts (decision 2200), and secret-held files (decisions 2100 and 2102) never enter the text tree.

A session file starts with front matter that holds only facts. Its body holds derived text, and every body line starts with the turn and a field, such as `t1 pr:` or `t1 error:`, so a grep match names its session by file name and its turn by line.

The indexer rewrites a session file after a turn ends, at most once every 10 seconds per session, by writing a temporary file and renaming it over the old one. Whenever a connection secret (decision 2000) is added or rotated, the daemon atomically re-scrubs affected text-tree files via temporary write and rename so previously written lines cannot retain the secret on disk. A file named `FORMAT.md` describes the format, versioned as `vapor-text.v1`, and a change of meaning moves to a new folder. The tree carries a marker that keeps Spotlight out of it.

On a device that did not run the session, the file holds the synced facts and derived text and says the content is remote. It never holds content.

## Alternatives

- Include mission-scoped, shared-space, or Field memory records in the text tree. Rejected because filesystem grep cannot enforce mission grants, membership revocations, or historical witness lineage checks.
- One file per turn. A million files make directory scans and grep slow.
- A FUSE file system rendered on demand. It needs a kernel extension or macFUSE, and it stops when Vapor stops.
- No tree, only deep search through Vapor. Grep could not run without Vapor.

## Consequences

- A second derived copy of summaries sits on disk in a `0700` directory, about 600 bytes per turn, restricted strictly to personal, unscoped, globally agent-visible records.
- Every privacy setting and connection secret addition or rotation covers the tree atomically: with `trail.derived` off it holds facts only, and forgetting a trail deletes its file.
- A phone keeps no text tree, because agents have no shell there.
