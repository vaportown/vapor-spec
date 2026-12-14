# 2102. Paired preview streaming and unified encrypted block sync

## Status

proposed

## Context

Decision 2101 requires paired devices to open read-only previews of files and media on a host machine without copying them into the library or leaking host paths, while mobile attachments larger than 256 KiB exceed the inline `dispatch-capture-v1` frame budget.

Designing two separate chunk protocols (64 KiB preview chunks vs. 1 MiB sync blocks) duplicates framing, caching, and AEAD logic. Holding long-lived pinned file descriptors on active workspace files during a mobile video preview would also lock files on Windows NTFS and break compilers or coding agents. Conversely, running a `127.0.0.1` HTTP `206` listener inside an iOS app triggers App Transport Security scrutiny and background-audio socket suspension.

## Decision

1. **One unified 256 KiB end-to-end encrypted block format:**
   - Use a single **256 KiB (`262,144` byte) AES-256-GCM block format** for both paired-host read-only previews and cross-device `vapor-files` blob sync (`All` / `OnOpen`) plus mobile-to-host uploads above 256 KiB (`dispatch-upload-v1`).
   - Bind `(file_or_ref_id || block_index || total_blocks || revision_or_epoch)` in every block's AEAD AAD so streaming and on-open readers authenticate every block before consuming it and cannot be fed spliced or reordered blocks.
   - Because blocks are end-to-end encrypted at the application layer, the same protocol runs identically over Cloud Relay or a direct LAN connection when host and viewer share a local network.
2. **Paired-host read-only previews (`files.preview.from-paired-host`):**
   - Hosts mint opaque, expiring preview references (`p_...`, 15-minute sliding TTL, 2-hour hard cap, max 256 per pairing) bound to `(host_device_id, peer_device_id, session_id, target, revision)`.
   - Never hold long-lived open file descriptors across a preview session (preventing NTFS file locks on Windows). On every range read, recheck `same_link()`, session permission, reference expiry, `O_NOFOLLOW`/`FILE_FLAG_OPEN_REPARSE_POINT`, and pre/post `fstat` (`dev, ino, size, mtime_nsec, ctime_nsec`), revoking the reference with `409 Conflict` on any drift.
   - Screen text previews on the host against an immutable in-memory snapshot taken at mint time; refuse matches with `SecretHeld` (reason only, never excerpts). Validate container magic bytes for media previews and forbid external/alias media track references.
   - Implement the 4 MiB in-memory ring cache, prefetching, and encrypted range fetcher **once inside `vapor-app-core`** (`read_preview_range`), called in-process by thin native adapters (`AVAssetResourceLoaderDelegate` on Apple, `Media3 BaseDataSource` on Android) with zero disk copy, neutral lock-screen metadata, external playback disabled, and `FLAG_SECURE` on Android.
3. **Cross-device `vapor-files` blob sync and larger mobile uploads:**
   - Seal each file's random 32-byte `file_key` inside `FileMeta` to the device group, use ciphertext-addressed or upload-lease-bound block IDs (never plaintext hashes) on relay object storage, and verify every block and the whole-file `sha256` before admitting into `vapor-files`.
   - Distinguish **uncommitted upload staging blocks** (not yet a Vapor file; subject to per-account in-flight staging quota and 24-hour TTL reaping) from **committed Vapor files** (protected by `files.delete.person-or-rule`). Evicting an `OnOpen` local cache entry never deletes the manifest record or moves the file to trash.

## Alternatives

- Run a `127.0.0.1:0` HTTP `206` loopback proxy inside `vapor-app-core` on iOS. Rejected because iOS App Transport Security and background-audio socket suspension complicate local TCP listeners when Apple already has `AVAssetResourceLoaderDelegate` in `vapor-mac`.
- Hold pinned open file descriptors on workspace files for the duration of a mobile preview. Rejected because open FDs lock active workspace files on Windows NTFS.
- Keep separate 64 KiB preview chunks and 1 MiB sync blocks. Rejected because one 256 KiB block format unifies caching, prefetching, and AEAD verification.

## Consequences

- `vapor-app-core` owns all preview caching, prefetching, and block decryption once across Apple, Android, and desktop surfaces.
- Mobile devices can upload full-resolution photos, PDFs, audio, and video resumable across backgrounding without blocking the relay WebSocket.

### Open risks

- Unoptimized MP4/MOV recordings with `moov` at EOF trigger an initial tail probe before frame 1 renders; `vapor-app-core` prefetching should fetch the first and last blocks concurrently on open.
- Text secret screening covers text kinds only; screenshots or raster PDFs containing secrets are not OCR-screened.
