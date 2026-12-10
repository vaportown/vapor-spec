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

spec[files.desktop.local-copy]
A desktop device MUST keep a whole local copy of every Vapor file it holds, readable by path, and MUST hold every file whose placement says every desktop.
- status: accepted
- source: owner 2026-12-08
- applies: core, mac
- evidence: test

spec[files.free.local]
Every Vapor feature that makes files MUST support keeping and exporting them on the device with a free plan.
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
Every deletion and every expiry of a Vapor file MUST put it in the trash, and Vapor MUST remove it only after the person has been shown it in a notice and at least thirty days have passed, unless the person chose to delete it at once in the Vapor app.
- status: proposed
- source: decisions/2100-local-files-and-trash.md
- applies: core, mac, ios
- evidence: test, model
- critical: yes

spec[files.delete.mass-pause]
When an actor or device reaches the daily threshold for the number or size of files moved to the trash, Vapor MUST pause every permanent removal until the person decides.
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
