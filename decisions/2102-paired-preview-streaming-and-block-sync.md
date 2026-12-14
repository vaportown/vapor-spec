# 2102. Paired preview streaming and parameterized encrypted block sync

## Status

proposed

## Context

Decision 2101 requires paired devices to open read-only previews of files and media on a host machine without copying them into the library or exposing host paths, while mobile attachments larger than 256 KiB exceed the inline `dispatch-capture-v1` frame budget.

Ephemeral range previews benefit from 256 KiB blocks so media scrubbing and partial seeks stay responsive, whereas `vapor-files` storage and cross-device sync persist 1 MiB (`FileMeta.block_size = 1,048,576`) blocks with origin-minted `f_...` and `b_...` manifest identifiers keyed by each host's local `file_standalone_key`. Forcing stored files onto 256 KiB blocks quadruples per-file manifest entries and object requests, while recomputing `f_...` or `b_...` on a receiving device fails because `file_standalone_key` never leaves its origin host. Addressing relay object storage by plaintext-convergent `b_...` identifiers would also reveal duplicate blocks across files and vapor.town accounts.

Holding long-lived open file descriptors on workspace files during a mobile video preview locks files on Windows NTFS and breaks compilers or coding agents. Conversely, running a `127.0.0.1` HTTP `206` listener inside an iOS app triggers App Transport Security scrutiny and background-audio socket suspension.

## Decision

1. **One parameterized `AES-256-GCM` block sealer across preview and storage block sizes:**
   - Share one parameterized `AES-256-GCM` block sealer across paired-host previews, `vapor-files` sync, and mobile uploads, parameterized by `block_size` and domain-separated associated data.
   - Keep **256 KiB (`262,144` byte)** encrypted blocks for ephemeral paired-host range previews (`p_...`), and keep **1 MiB (`FileMeta.block_size = 1,048,576` byte)** encrypted blocks as the default for `vapor-files` sync (`All` and `OnOpen`) and mobile-to-host uploads above 256 KiB (`dispatch-upload-v1`), while readers honor each row's recorded `FileMeta.block_size`.
   - Bind `(domain || file_or_ref_id || block_index || total_blocks || block_size || revision_or_epoch)` in every block's AEAD associated data so streaming and on-open readers authenticate every block before consuming it and cannot be fed spliced, truncated, or reordered blocks.
   - Because blocks are encrypted end to end at the application layer, the same framing runs identically over the relay or a direct LAN connection when host and viewer share a local network.
2. **Paired-host read-only previews (`files.preview.from-paired-host`, `files.preview.range-encrypted`):**
   - Hosts mint opaque, expiring preview references (`p_...`, 15-minute sliding TTL, 2-hour hard cap, max 256 per pairing) bound to `(host_device_id, peer_device_id, session_id, target, revision)` and served in 256 KiB encrypted blocks.
   - Never hold long-lived open file descriptors across a preview session (preventing NTFS file locks on Windows). On every range read, recheck `same_link()`, session permission, reference expiry, `O_NOFOLLOW`/`FILE_FLAG_OPEN_REPARSE_POINT`, and pre/post `fstat` (`dev, ino, size, mtime_nsec, ctime_nsec`), revoking the reference with `409 Conflict` on any drift.
   - Screen text previews on the host against an immutable in-memory snapshot taken at mint time; refuse matches with `SecretHeld` (reason only, never excerpts). Validate container magic bytes for media previews and forbid external or alias media track references.
   - Implement the 4 MiB in-memory ring cache, prefetching, and encrypted range fetcher once inside `vapor-app-core` (`read_preview_range`), called in-process by thin native adapters (`AVAssetResourceLoaderDelegate` on Apple, `Media3 BaseDataSource` on Android) with zero disk copy, neutral lock-screen metadata, external playback disabled, and `FLAG_SECURE` on Android.
3. **Origin-minted logical manifest IDs and ciphertext-addressed R2 sync blocks (`files.sync.encrypted-blocks+2`):**
   - Treat `f_...` and `b_...` in `FileMeta` as origin-minted logical manifest identifiers. Receiving devices never recompute `f_...` or `b_...` with a receiver's host-local `file_standalone_key`; they verify integrity via per-block `AES-256-GCM` authentication tags and the whole-file plaintext `FileMeta.sha256` before admitting a file into `vapor-files`.
   - Seal each file's random 32-byte `file_key` inside `FileMeta` to the device group, and address encrypted sync and upload-staging blocks on Relay R2 object storage strictly by **ciphertext SHA-256** (never by plaintext SHA-256 or plaintext-convergent `b_...`).
   - Distinguish **uncommitted upload staging blocks** (not yet a Vapor file; subject to in-flight staging quota per vapor.town account and 24-hour TTL reaping) from **committed Vapor files** (protected by `files.delete.person-or-rule`). Evicting an `OnOpen` local cache entry leaves the manifest record intact and never moves the file to trash.

## Alternatives

- Force stored `vapor-files` sync blocks down to 256 KiB to match range previews. Rejected because quadrupling block counts inflates `FileMeta` manifests and R2 object requests when a parameterized sealer shares the same AEAD logic across 256 KiB previews and 1 MiB storage blocks.
- Recompute `f_...` and `b_...` on receiving hosts or address R2 objects by `b_...`. Rejected because `file_standalone_key` is host-local and plaintext-derived block keys leak content convergence to object storage.
- Run a `127.0.0.1:0` HTTP `206` loopback proxy inside `vapor-app-core` on iOS, or hold pinned open file descriptors on workspace files during previews. Rejected because iOS background-audio suspension complicates loopback listeners and open FDs lock workspace files on Windows NTFS.

## Consequences

- `vapor-app-core` shares one parameterized AEAD block sealer across 256 KiB paired previews and 1 MiB (or row-specified `FileMeta.block_size`) file sync and mobile uploads.
- Cross-device sync preserves origin-minted `f_...` and `b_...` manifest references while keeping Relay R2 object keys opaque as ciphertext SHA-256 digests.

### Open risks

- Unoptimized MP4/MOV recordings with `moov` at EOF trigger an initial tail probe before frame 1 renders; `vapor-app-core` prefetching should fetch the first and last preview blocks concurrently on open.
- Text secret screening covers text kinds only; screenshots or raster PDFs containing secrets are not OCR-screened.
