# 1004. A project's id comes from its remote, joined by history

## Status

proposed

## Context

Today Vapor names a project by its folder. Two clones with different folder names are two projects, and two unrelated repositories named `api` are one. Session lists, project colours, search, and the person's other devices all need one project id that is the same on every host.

## Decision

A project id is `pj_` followed by a hash of one key, chosen in this order:

- The canonical forge repository key of the folder's remote. The remote is `upstream` if one exists, else the remote the branch tracks, else `origin`, else the first by name.
- With git but no forge remote, the repository's smallest root commit.
- Otherwise the folder on this host. That id is provisional and exists on this host alone.

Keys join into one project when they share a root commit, when a tool output says the repository moved, or when they were found in the same folder on the same host. The group's id is the id of a remote key if the group has one, else of a root commit key, else of a folder key, and the smallest within that kind. So a provisional id never names a group once a lasting key exists.

Every surface and record names a project as `project/<id>` with this id. Old ids resolve through an alias table.

## Alternatives

- Root commit only. Vapor must walk history before any id exists.
- The forge's numeric repository id. It needs the network.
- The folder name. It keeps today's collisions.

## Consequences

- Work on a fork counts as the upstream project. Vapor takes this default until the owner rules otherwise.
- A repository created and pushed in one session starts under its provisional id and joins its remote id at the push.
- Alias tables merge by union, so every host converges on the same group and the same id.
- Copies made from a template share no history and stay separate projects.
