# 1404. End-to-end device-group sealing for personal sync

## Status

proposed

## Context

Personal sync stores row mutations in Relay D1 and larger encrypted objects in Relay R2 across a person's paired devices. Blanked session fields (decision 1609) and facet allow-lists (decision 1612) keep prompts, paths, and repository names out of D1 while records travel unsealed, whereas personal Forum posts, writings, library items, session titles, and digests require confidentiality at rest on the relay without breaking column-level hybrid logical clock (HLC) merges, idempotent outbox retries, R2 reference-counted garbage collection, or released v1 Mac and iOS clients.

Three failure modes arise if encryption is layered naively onto the sync engine:

1. Binding AEAD associated data to mutable outer row metadata (`row.hlc` or `row.fence`) invalidates untouched encrypted columns whenever another device updates a sibling column and advances `row.hlc` or increments `row.fence`.
2. Encrypting rows on the fly during HTTP push generates a fresh nonce and distinct ciphertext on every retry, breaking byte-identical retry deduplication on `APPEND_ONLY_TABLES`.
3. Hiding R2 object digests solely inside encrypted columns prevents Relay R2 garbage collection from tracing live references, while placing file paths, URLs, or repository names inside plaintext primary keys leaks workspace metadata outside the ciphertext.

## Decision

1. **Epoch-derived sealing keys from `vapor-device` (`HKDF-SHA-256`):**
   - Derive personal D1 and R2 sync keys via `HKDF-SHA-256` from `vapor-device`'s X-Wing-sealed device-group epoch key (decision 1403), domain-separated by `(group_id, key_epoch, namespace, purpose)`.
2. **Column-HLC associated data and outbox ciphertext persistence (`crypto.sync.column-sealed`):**
   - Encrypt sealed columns with `AES-256-GCM` using a 96-bit random nonce and bind associated data strictly to that column's own HLC stamp `_col_hlcs[col_name]`: `(group_id, key_epoch, namespace, table_name, pk, col_name, col_hlc, sorted_blob_refs)`.
   - Never bind per-column associated data to outer mutable `row.hlc` or `row.fence`, so concurrent edits to disjoint columns merge deterministically without invalidating sibling ciphertexts.
   - Seal columns and persist the resulting ciphertext inside the local sync outbox before the first push attempt so retries, including `APPEND_ONLY_TABLES` idempotency checks, resend byte-identical ciphertext.
3. **Opaque primary keys and authenticated outer `blob_refs` (`crypto.sync.opaque-keys-and-blobs`):**
   - Carry an outer cleartext `blob_refs: ["<ciphertext_sha256>"]` list on synced rows that reference encrypted R2 objects, and authenticate `sorted_blob_refs` inside the column's associated data so the relay cannot strip or substitute references undetected and Relay R2 garbage collection preserves every live encrypted object.
   - Require plaintext primary keys (`pk`) and routing columns in synced tables to use opaque random identifiers or keyed digests, forbidding file paths, URLs, or repository names in cleartext `pk`s.
4. **Compatibility with released v1 apps and capability-gated cutover (`sync.compat.released-apps+2`, `sync.sealed.companion-cutover`):**
   - Leave legacy `core_tasks` outer fields untouched in their blanked, neutral-title form so released v1 Mac and iOS apps continue decoding session rows (`sync.compat.released-apps+2`). Place sealed session fields and rich facets in a companion `_sealed` column or v2 synced table.
   - Retire v1 plaintext Forum dual-writes only after every active device in the `vapor-device` group advertises `sealed-sync-v1`.
5. **Persistent D1 sync vs. transient live relay (`digest.sealed+2`):**
   - Digests (turn summaries, chapter summaries, ask lines, extracted items, and generated titles) stored in persistent D1 sync are always sealed to the device group. Turning on `trail content relay` (decision 0606) permits transient device-to-device streaming over TLS and never stores unsealed digest text in Relay D1.

## Alternatives

- **Row-level AEAD bound to `row.hlc` or `row.fence`.** Rejected because per-column LWW merges advance `row.hlc` and guarded Forum transitions advance `row.fence` without re-encrypting untouched columns owned by other writers.
- **Re-encrypt outbox payloads on each push attempt.** Rejected because fresh random nonces produce distinct ciphertexts on network retries, violating byte-identical retry checks on append-only sync tables.
- **Encrypt existing `core_tasks` columns in place or drop v1 Forum writes immediately.** Rejected because released v1 Mac and iOS clients expect readable outer `core_tasks` schemas and unsealed v1 Forum rows until upgraded devices advertise `sealed-sync-v1`.

## Consequences

- Relay D1 and R2 operators observe opaque row keys, column timestamps, ciphertext sizes, and ciphertext SHA-256 object references, never prompts, summaries, notes, Forum bodies, paths, URLs, or repository names.
- Devices joining the `vapor-device` group receive wrapped X-Wing epoch keys to decrypt historical and live personal sync rows, while released v1 apps continue rendering neutral session placeholders until updated.
