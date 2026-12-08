# 0804. One table for every key that can carry a path or session content

## Status

proposed

## Context

Today the relay removes two path-bearing keys from what it sends. The frozen relay formats carry absolute paths in a session's working folder and in a project's path, which the iOS app and the cloud show. A rename gives every key a second name, and several seams add new keys that hold paths. A hand-written list per name would miss the next renamed key.

## Decision

One table, used by the relay and by the outbox scrubber, lists every path-bearing key under every name it has, together with the session's prompt. Each key has one class:

- `removed`: never sent off the machine.
- `content`: sent through Cloud Relay only while the person has allowed session content to leave the machine. A session's prompt and working folder are in this class on every new wire format.
- `shown`: sent as today, on frozen formats only.

A test walks the fixtures of both wire versions after redaction, with session content allowed and not allowed. It fails when a `removed` key is present, when a `content` key is present without permission, and when a value that looks like an absolute path sits under a key the table does not list.

## Alternatives

- **Remove every path from relay traffic now.** A byte change to frozen formats that the iOS app and the cloud would feel, which the owner should choose.
- **Keep two hand-written key lists.** The next renamed key leaks.

## Consequences

- New wire formats send no local path and no prompt by default.
- Whether the frozen formats keep sending the working folder and the project path is one visible choice for the owner.
