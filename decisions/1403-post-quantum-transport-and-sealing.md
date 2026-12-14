# 1403. Hybrid post-quantum transport, device-group sealing, and algorithm-agile signing

## Status

accepted

## Context

Vapor links hosts, phones, and the relay at vapor.town over TLS, seals long-lived keys inside the device-group chain, and verifies release manifests and plugin bundles with public-key signatures. Classical asymmetric key exchange (X25519, ECDH) is exposed today to harvest-now-decrypt-later collection, where recorded ciphertexts can be decrypted once a cryptographically relevant quantum computer exists.

Symmetric encryption and hashes at 256-bit strength (AES-256-GCM, SHA-256, HKDF-SHA-256, HMAC-SHA-256, BLAKE2b-512) retain post-quantum security margin under Grover's algorithm and do not need replacement. Classical signatures (Ed25519, ES256) cannot be retroactively forged to read past traffic, but wire formats and key rings are hard to migrate after release keys and device chains are in use.

On 2026-12-09 the owner approved adopting hybrid post-quantum key exchange across transport and device-group boxes without breaking binary size budgets, and making release and plugin signing schemas algorithm-agile before key rings freeze.

## Decision

- **Hybrid post-quantum TLS 1.3 for every remote connection.** Rust clients (`vapord`, `vapor-app-core`, `vapor-view`) MUST offer and prefer the standard TLS 1.3 hybrid group `X25519MLKEM768` (combining classical X25519 with NIST FIPS 203 ML-KEM-768) ahead of classical groups, using a compact pure-Rust ML-KEM implementation alongside the existing `ring` provider so static Linux musl and Apple XCFramework binaries stay inside their size budgets. Apple clients (`Vapor.app`, `VaporIOS`, `Vapor Browser`) use the system TLS 1.3 stack (which negotiates `X25519MLKEM768` natively on macOS 26 and iOS 26) and enforce TLS 1.3 as the minimum protocol for non-loopback relay endpoints. `vapor.town` and `registry.vapor.town` serve TLS 1.3 with `X25519MLKEM768` enabled at the Cloudflare edge.
- **Hybrid X-Wing device-group boxes before sealing ships.** Device-group records (`vapor-device`) accept hybrid **X-Wing** (`X25519` + `ML-KEM-768`, 1,216-byte public encapsulation key) box keys and raise the sealed epoch box ceiling to at least 2,048 bytes so epoch keys sealed for a person's own devices resist harvest-now-decrypt-later collection from the first release that seals them.
- **Algorithm-agile release and plugin signing.** Release manifests (`vapor-release.json`) and plugin bundles (`.vpkg`) carry algorithm-tagged signature entries (`ed25519:...`, `mldsa65:...`). `vapor-update` groups key-ring keys by algorithm family (`required` vs. staged `optional`), requires one valid signature from every `required` family, ignores unrecognized `<alg>:` signature lines up to a fixed line cap, and requires retroactively co-signing every non-EOL rollback target manifest before promoting a staged post-quantum family such as NIST FIPS 204 ML-DSA-65 to `required`.
- **256-bit symmetric and hash baselines stay unchanged.** Local at-rest sealing (`AudioSeal`, journals, caches), token hashing, and content addressing continue using `AES-256-GCM`, `SHA-256`, `HKDF-SHA-256`, `HMAC-SHA-256`, and `BLAKE2b-512`.
- **Honest upstream boundaries.** WebAuthn/FIDO2 passkeys (`ES256`/`RS256`), Apple APNs JWTs (`ES256`), Sparkle 2 appcast signatures (`Ed25519`), Apple Developer ID notarization, and WebRTC DTLS follow their respective upstream standards. Vapor stores explicit algorithm identifiers so post-quantum COSE and framework upgrades plug in without schema rewrites.

## Alternatives

- **Switch `rustls` from `ring` to `aws-lc-rs`.** Standard and supported out of the box, but adds C/CMake cross-compilation overhead for `aarch64-unknown-linux-musl` and Apple XCFrameworks and grows static release binaries by roughly 1 to 2 MiB against tight release budgets.
- **Keep pure X25519 in `vapor-device` until a later `v2` protocol.** Leaves early device-group epoch boxes exposed to retrospective decryption and forces a breaking migration of every device group once sealing ships.
- **Replace AES-256-GCM and SHA-256 immediately.** Adds churn and complexity without meaningful security gain against current quantum models.

## Consequences

- `vapor` adds a pure-Rust `X25519MLKEM768` `SupportedKxGroup` over `ring` and verifies hybrid handshake negotiation in fast loopback tests.
- `vapor-device` supports hybrid X-Wing box keys and larger sealed boxes while keeping deterministic canonical encoding and bounded record sizes.
- `vapor-update` and `vaportown/apps/registry` support algorithm-tagged multi-signature verification ahead of ML-DSA-65 adoption.
- `vapor-mac` enforces TLS 1.3 for remote relay connections, and `vaportown` publishes a living Cryptographic Bill of Materials (CBOM) and verification guide.
