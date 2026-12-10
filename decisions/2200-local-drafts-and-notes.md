# 2200. Local drafts and notes

## Status

proposed

## Context

Someone may start a prompt, put it aside, and later keep it as a note. They may also want to see what a session actually received. A writing needs an identity independent of its label, its current editor, and the session that receives it.

## Decision

Keep draft prompts, sent prompts, and notes in the daemon as writings. Converting an unsent writing between a draft and a note preserves its identity. A send records the request and the session, and freezes the content used for that send. A person can still edit its label. Keeping another editable copy records which writing it came from.

Store Markdown as text. The editor can wrap a long line, show an attachment as a chip, or fold pasted code. The stored text preserves the indentation, line endings after paste normalization, links, and final newline. A terminal editor can work on a temporary file readable and writable only by its owner.

Keep the path of a referenced file on the host that owns the file. Publish writing changes by record id and state. Keep editing history local. Attribute changes to the person using the local daemon's credentials and refuse a session credential on the same routes.

## Alternatives

Separate tables for drafts and notes would require moving their attachments and history during conversion. Saving a new record for every send retry could start duplicate sessions. Storing the rendered editor text would discard the Markdown behind a folded paste or attachment.

## Consequences

A retry can look up its existing send before launching a session. A copied writing can be edited independently. Recovering a deleted writing also needs the references to its attachments. A person who wants an attached file copied into Vapor can import it separately.
