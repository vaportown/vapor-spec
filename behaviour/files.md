# Vapor files

Vapor keeps finished files that someone chose to put in its store. The following statements describe import, local access, and recovery from deletion.

spec[files.definition.explicit-act]
Bytes MUST become a Vapor file only when Vapor made them, a person pasted them into a Vapor surface, Vapor fetched them from an address a person or agent gave it, or a person or agent imported one file by an explicit action.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios
- evidence: test
- critical: yes

spec[files.sync.only-vapor-files]
Vapor MUST NOT sync a file that is not a Vapor file, and MUST NOT watch or import a folder.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac, ios
- evidence: test
- critical: yes

spec[files.ingest.bytes-not-paths]
The file store MUST take a file's bytes at import and MUST NOT record or read again the path they came from.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac
- evidence: test
- critical: yes

spec[files.ingest.regular-only]
An import MUST refuse a folder, a symbolic link, a device, a pipe, and a file that changed while it was read.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac
- evidence: test
- critical: yes

spec[files.name.basename]
A Vapor file's name MUST be a single name with no folder separators, and no synced value that describes a file or an attachment MUST hold a path.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core
- evidence: test
- critical: yes

spec[files.store.owner-only]
Every folder of the file store MUST be readable only by the person's operating system user.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac
- evidence: test

spec[files.store.checked]
Vapor MUST check a stored file against its recorded digest before it uploads or serves it, and MUST set aside and report a file that does not match or that the manifest does not name.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core
- evidence: test

spec[files.secrets.screened]
Vapor MUST screen a text file for secrets before sealing it, and MUST keep a file that matches on its device until the person decides.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac
- evidence: test
- critical: yes

spec[files.agents.scoped-access]
A caller presenting a session token MUST be able to read, attach, or trash only Vapor files that the session created or that were explicitly granted or delivered to that session, and MUST NOT access secret-held files, global object-store paths, or cross-session trash.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core
- evidence: test
- critical: yes

spec[files.size.cap]
Vapor MUST refuse to import a file over the person's size cap and MUST say the file's size and the cap.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac
- evidence: test

spec[files.immutable]
A Vapor file's bytes MUST NOT change after it is stored. A changed version MUST be a new file.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core
- evidence: test

spec[files.placement.by-kind]
The person MUST be able to see and change where each kind of file is kept. The choices are every desktop, on open, or only on the device that made the file.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test

spec[files.desktop.local-copy]
A desktop device MUST keep a whole local copy of every Vapor file it holds, readable by path, and MUST hold every file whose placement says every desktop.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac
- evidence: test

spec[files.free.local]
Every Vapor feature that makes files MUST work locally without signing in or paying. The person MUST be able to export the files.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test

spec[files.delete.person-or-rule]
A Vapor file MUST be removed only as the result of a person's deletion or of a retention rule the person can see and change, and never because of a quota, eviction, or garbage collection.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, web, mac, ios
- evidence: test, model
- critical: yes
- note: Agents can call the person's routes with the local token. Their deletions are attributed and pass through the same trash, notice, and pause.

spec[files.delete.through-trash]
A deletion or expiry MUST put the file in the trash. Routine removal MUST wait for both 30 days in the trash and seven days after a notice shown to the person naming that file. Immediate removal MUST require the Vapor app's explicit confirmation for the named files.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test, model
- critical: yes

spec[files.delete.mass-pause]
Vapor MUST count distinct files and their bytes moved to the trash across all actors and devices over the past day. Reaching either threshold MUST pause routine removal until the person confirms or restores.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test, model
- critical: yes

spec[files.reference.revives]
A file that a live record on any device references MUST survive a concurrent deletion made on another device.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test, model
- critical: yes
- note: Model: TLA+ `specs/FileGc.tla`, `ReferencedHeld`.

## Attach and share

spec[files.compose.system-pickers]
On iOS and Android, the attachment menu MUST offer the photo library first, then the camera, then the system file picker. Desktop apps MUST offer the system file picker.
- status: accepted
- source: owner 2026-12-10
- applies: ui, ios, mac
- evidence: journey

spec[files.compose.system-share]
Vapor MUST accept text, links, images and files from the platform's share interface into the prompt draft on mobile and desktop.
- status: accepted
- source: owner 2026-12-10
- applies: ui, ios, mac
- evidence: journey

## Preview a session attachment

spec[files.preview.read-only-sheet]
A session MUST show a file reference as a chip with its name and type. Opening a supported file MUST show a read-only preview in a sheet.
- status: retired
- source: owner 2026-12-10
- applies: ui, ios, mac, trail-ui
- evidence: test, journey
- replaced-by: files.preview.panel

spec[files.preview.from-paired-host]
A person on a paired device MUST be able to open a read-only preview of a file referenced by a session on their other host.
- status: accepted
- source: owner 2026-12-10
- applies: core, ui, ios, mac
- evidence: test, journey
- note: Milestone MVP

spec[files.preview.host-reference]
The host MUST issue a preview reference only for a file the person selected or allowed that session to read. It MUST check the pairing, session and reference before serving bytes.
- status: proposed
- source: decisions/2101-attach-share-and-preview.md
- applies: core, ui, ios, mac
- evidence: test, journey
- critical: yes

spec[files.preview.range-encrypted]
Bytes served for a paired preview MUST be encrypted end to end in authenticated 256 KiB blocks bound to the preview reference and block index, and the host MUST recheck the pairing, session permission, reparse-point safety, and file revision on every range request without holding long-lived open file descriptors on workspace files.
- status: proposed
- source: decisions/2102-paired-preview-streaming-and-block-sync.md
- applies: core, ios, mac
- evidence: test
- critical: yes

spec[files.preview.no-library-copy]
Opening a paired preview MUST NOT import the file into the viewer's file library or persist unencrypted media bytes to disk outside a bounded volatile playback buffer, and MUST keep lock-screen metadata neutral.
- status: proposed
- source: decisions/2102-paired-preview-streaming-and-block-sync.md
- applies: ui, ios, mac
- evidence: test

spec[files.preview.secret-held]
Before serving a paired preview of a text file, the host MUST screen an immutable snapshot for secrets and MUST refuse to serve bytes for a file that matches, reporting only the hold reason.
- status: proposed
- source: decisions/2102-paired-preview-streaming-and-block-sync.md
- applies: core, ui, ios, mac
- evidence: test
- critical: yes

spec[files.sync.encrypted-blocks+2]
When Vapor transfers file bytes between devices for sync or for an attachment larger than the inline capture limit, it MUST encrypt blocks end to end at the file's recorded block size (1 MiB by default) using a parameterized `AES-256-GCM` sealer with a per-file key sealed to the device group, authenticating file identity, block size, and block index in associated data, and MUST address remote sync and staging blocks strictly by ciphertext `SHA-256`. Receiving devices MUST treat origin-minted file and block manifest identifiers as logical IDs without recomputing them from a host-local key, verifying every block's authentication tag and the whole-file plaintext `SHA-256` before admitting the file.
- status: proposed
- source: decisions/2102-paired-preview-streaming-and-block-sync.md
- applies: core, mac, ios, web
- evidence: test
- critical: yes

spec[files.cache.eviction-not-deletion]
Evicting cached bytes for an on-open file MUST leave the manifest record intact, MUST NOT move the file to trash, and MUST NOT evict an origin-only file, a pinned file, or an every-desktop file on a desktop host; uncommitted upload staging blocks MAY expire after their staging TTL before a file is admitted.
- status: proposed
- source: decisions/2102-paired-preview-streaming-and-block-sync.md
- applies: core, mac, ios
- evidence: test
- critical: yes
