# 0808. Storage follows the wire rule

## Status

proposed

## Context

Some stored formats are read by other releases and other hosts: synced session rows, the pool file, and sync envelopes. Renaming them in place breaks a downgrade and mixed-version sync. Other stored names are local to one host. The daemon's store does not check a schema version today, and Vapor Trail refuses a newer one and then stops metering.

## Decision

A stored format that another release or another host reads is frozen and replaced, never renamed in place. Host-local columns and keys are renamed in place only after a release that refuses a newer store version has shipped, and only after the migration copies the store beside itself. From that release on, every release either reads the data or refuses to start with a message that names the fix. Vapor Trail adds views and renames nothing in place.

## Alternatives

- **Rename every table now.** A migration with no behaviour gain, shortly before the session store is replaced.
- **Never rename storage.** The compatibility code would never shrink.

## Consequences

- A compatibility reader for the frozen rows exists until the new session store imports them.
- Going back to a release from before the refusal release means restoring the copy, and the release notes say so.
