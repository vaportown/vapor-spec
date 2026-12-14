# 2100. Local files and trash

## Status

proposed

## Context

A person can keep a file they made or imported in Vapor. A path only identifies a file on one computer. Its contents can change while Vapor is reading it. A single file may also belong to several records, and a device can be offline when another device moves a record to the trash.

## Decision

- Copy the finished bytes of one regular file from the same open file descriptor. Check that the file stayed the same through the end of the read. Save its display name without the source path.
- Keep a private local store. Identify the contents by digest. Check them on read, report unexpected files, and hold text with possible secrets on the device where it arrived. Restrict callers authenticating with a session token strictly to files that session created or was explicitly granted or delivered, excluding secret-held files, global object paths, and cross-session trash (`files.agents.scoped-access`).
- Give each kind of file a default for where it is kept. The person can change the default.
- Moving a file to the trash records who did it, on which device, and which visible retention rule requested it, if any. The person can restore it. A live reference or a device pin keeps the file.
- Allow routine removal only after 30 days in the trash and seven days after a notice that names the file. Pause routine removal when all actors and devices together trash 200 distinct files or 1 GiB in a rolling day. Show which actors and devices contributed to the count. The person can inspect the affected files and decide whether to continue.

The app records who requested immediate removal and from which device. Deleting a named file everywhere requires typed confirmation in the app. Attribution alone cannot establish who held a local credential.

## Alternatives

Watching a folder would import files without an explicit action. Using a source path again could read different bytes. Removing a file when any one record expires would lose files still used by another record.

## Consequences

Trash takes space during the recovery period. Reading the file a second time to verify the stored digest has a cost proportional to its size. Cross-device recovery also requires devices to exchange authenticated references and deletions.
