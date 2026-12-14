# Post-quantum cryptography

How Vapor protects remote transport, sealed device-group keys, and signed updates against harvest-now-decrypt-later collection and future quantum forgery. Decision 1403 explains each choice.

## Remote transport

spec[crypto.tls.hybrid-pq]
Every Rust client connecting to the relay, sync, or a TURN server over TLS MUST offer and prefer the hybrid post-quantum key exchange group `X25519MLKEM768` over TLS 1.3 while retaining classical fallback for peers that do not yet support it.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: core
- evidence: test
- critical: yes

spec[crypto.tls.min-version-apple]
The Mac and iOS apps MUST require at least TLS 1.3 when connecting to a non-loopback relay endpoint so system `X25519MLKEM768` negotiation cannot be downgraded to TLS 1.2.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: mac, ios
- evidence: test

spec[crypto.tls.edge-pq]
`vapor.town` and `registry.vapor.town` MUST serve TLS 1.3 with hybrid `X25519MLKEM768` key exchange enabled and strict transport security headers.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: web
- evidence: test

## Device-group sealing

spec[crypto.device.hybrid-box]
Device-group records MUST accept hybrid X-Wing (`X25519` + `ML-KEM-768`, 1,216-byte encapsulation key) box keys and sealed epoch boxes up to at least 2,048 bytes so epoch keys sealed for a person's devices resist harvest-now-decrypt-later collection.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: core
- evidence: test
- critical: yes

spec[crypto.sync.column-sealed]
Personal synced columns carrying personal or session content MUST be encrypted end to end with `AES-256-GCM` under keys derived via `HKDF-SHA-256` from the device group's X-Wing epoch key, binding associated data to `(group_id, key_epoch, namespace, table_name, pk, col_name, col_hlc, sorted_blob_refs)` rather than mutable outer row clocks or fences. Devices MUST persist sealed ciphertext in the local outbox before the first push so retries across append-only and mutable tables remain byte-identical.
- status: proposed
- source: decisions/1404-end-to-end-sealed-personal-sync.md
- applies: core, mac, windows, linux, ios, android, web
- evidence: test
- critical: yes

spec[crypto.sync.opaque-keys-and-blobs]
Synced rows MUST NOT place file paths, URLs, or repository names in plaintext primary keys, and rows referencing encrypted remote objects MUST list their ciphertext `SHA-256` digests in an outer `blob_refs` field authenticated inside the column's associated data so relay garbage collection preserves live encrypted objects.
- status: proposed
- source: decisions/1404-end-to-end-sealed-personal-sync.md
- applies: core, mac, windows, linux, ios, android, web
- evidence: test
- critical: yes

## Algorithm-agile signing

spec[crypto.update.signature-agility+2]
Release manifests verified by `vapor-update` MUST use algorithm-tagged public keys grouped into `required` and staged `optional` algorithm families, require one valid signature from every `required` family, ignore unrecognized `<alg>:` signature lines within a fixed line cap, and retroactively co-sign all non-EOL rollback target manifests before promoting a post-quantum family such as ML-DSA-65 to `required`.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: core
- evidence: test
- critical: yes

spec[crypto.registry.signature-agility]
Plugin bundles verified by the registry publisher and native clients MUST accept algorithm-tagged post-quantum co-signatures alongside Ed25519 without rejecting valid v1 bundles during transition.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: core, web
- evidence: test

## Symmetric and platform boundaries

spec[crypto.at-rest.aes256]
Local at-rest encryption in Vapor MUST use 256-bit authenticated encryption (`AES-256-GCM`) with `HKDF-SHA-256` key derivation and explicit associated data.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: mac, windows, linux, ios, android, core
- evidence: test

spec[crypto.passkey.alg-explicit]
Stored passkey records in Vapor Browser and `vapor.town` MUST record the explicit COSE algorithm identifier alongside the public key so post-quantum WebAuthn algorithms can be added without a breaking schema migration.
- status: accepted
- source: decisions/1403-post-quantum-transport-and-sealing.md
- applies: browser, web
- evidence: test

spec[crypto.android.keystore-hardware]
On Android, the device's P-256 presence key MUST be generated in Android Keystore (StrongBox when available, otherwise hardware-backed TEE) and MUST require per-operation Class 3 biometric authentication for every presence proof signature, and device signing keys, box keys, and device tokens MUST be sealed at rest and excluded from Android cloud backup and device-to-device transfer.
- status: proposed
- source: decisions/2604-android-native-app-and-mobile-qualification.md
- applies: android, core
- evidence: test
- critical: yes

spec[crypto.push.sealed-wake]
Push wake payloads delivered through third-party push networks (APNs or FCM) MUST NOT contain plaintext prompt text, model output, session titles, or file names; user-visible notification content MUST be decrypted on the device from payloads sealed with an epoch-derived symmetric key or fetched over an authenticated hybrid post-quantum TLS 1.3 connection.
- status: proposed
- source: decisions/2604-android-native-app-and-mobile-qualification.md
- applies: core, ios, android, web
- evidence: test
- critical: yes
