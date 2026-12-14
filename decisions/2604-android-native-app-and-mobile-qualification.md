# 2604. Native Android app in Kotlin and Jetpack Compose with physical mobile qualification

## Status

proposed

## Context

`vapor-app-core` already compiles for `aarch64-linux-android` and passes `shared-routing` tests on `android-emu`, and `vapor-ui` includes `VaporHaptics` for Android API 36. However, Android has no native app architecture decision, `build-android-surface.sh` still pins NDK r27 without 16 KB ELF page alignment required by Google Play, and `platforms.json` has zero physical-device runtime evidence for either `ios` or `android`.

Android also differs from Apple platforms in five concrete ways. First, `android:allowBackup="false"` alone does not block Android 12+ device-to-device transfer without explicit `android:dataExtractionRules`. Second, FCM data-only wakes arrive while the phone is locked, so the Keystore key that decrypts wake payloads must be separate from the biometric-gated `PresenceKey`, and using a symmetric push key derived from the X-Wing-sealed device-group epoch key keeps wakes well inside FCM's 4,096-byte cap. Third, routing sockets through Rust `vapor-tls` bypasses Android's system `OkHttp` network-change handling, so `ConnectivityManager.NetworkCallback` must explicitly reset sockets on Wi-Fi-to-cellular handoffs. Fourth, unlike Apple's US storefront link rule in decision 1402, Google Play prohibits external purchase links unless enrolled in the External Content Links Program. Fifth, simulators and emulators cannot validate real APNs/FCM Doze delivery, Secure Enclave/StrongBox Class 3 biometrics, physical cameras, or cellular handoffs.

## Decision

1. **Native Kotlin and Jetpack Compose over `vapor-app-core`:** Build the Android app in Kotlin and Jetpack Compose (`minSdk 28`, `targetSdk 35+`) over `vapor-app-core` (`--no-default-features --features surface,native-session`, keeping `rquickjs`, `wasmi`, and `oxc_*` out of the Android binary). Compile all native `.so` libraries (including JNA) with NDK r28+ and 16 KB ELF page alignment (`extractNativeLibs="false"`). Route relay and sync TLS traffic through `vapor-tls` (TLS 1.3 + `X25519MLKEM768`) wired to `ConnectivityManager.NetworkCallback` so sockets reset cleanly on Wi-Fi-to-cellular transitions.
2. **Shared `vapor-ui` tokens without Material You overrides:** Extend `vapor-ui` to emit static Kotlin design tokens (`IBM Plex` fonts + four appearance modes), keeping layout and projection logic in `vapor-app-core`. Use Material 3 Compose primitives skinned exclusively with `vapor-ui` tokens, with dynamic wallpaper colors (`dynamicColor`) disabled.
3. **Separated hardware-backed keys and backup exclusion:** Generate the device's P-256 `PresenceKey` in `AndroidKeyStore` (StrongBox preferred, TEE fallback) with `setUserAuthenticationRequired(true)` and per-operation Class 3 `BiometricPrompt.CryptoObject`. Keep a **separate** hardware-backed `AndroidKeyStore` `AES-256-GCM` wrapping key with `setUserAuthenticationRequired(false)` (`setUnlockedDeviceRequired(false)` after first unlock) to seal `SignKey`, `BoxKey`, epoch push keys, and device tokens in `noBackupFilesDir` so locked-screen FCM wake decryption works without prompting biometrics. Set both `android:allowBackup="false"` and explicit `android:dataExtractionRules` excluding all Vapor databases, keys, and tokens from cloud backup and device-to-device transfer.
4. **End-to-end sealed FCM wakes:** Use data-only FCM messages (`notification` block omitted) sealed with `AES-256-GCM` using a symmetric push key derived via `HKDF-SHA-256` from the current X-Wing-sealed device-group epoch key with AAD `(device_id || epoch || msg_id)` so Google never sees prompts, titles, or filenames. Retain the previous epoch key briefly across non-revocation rotations for in-flight wakes, and drop it immediately on device revocation. Use `priority: "high"` only when guaranteed to post a visible user notification immediately, and degrade gracefully when Google Play Services is absent.
5. **System pickers, Share target, and Media3 previews:** Follow decision 2101's menu order (Photo Picker `PickVisualMedia` with zero storage permissions -> Camera `TakePicture` with EXIF stripping -> SAF `OpenDocument` with persistable URI or immediate private staging), provide an `ACTION_SEND` review activity, and render read-only inline previews with Compose text, Coil, `PdfRenderer`, and Jetpack Media3 (`ExoPlayer`).
6. **Google Play neutral companion mode:** Distribute the Google Play Android app free with no in-app purchase, requiring a `vapor.town` account with in-app deletion, and showing no price, purchase wording, or external subscribe link on any Play storefront unless enrolled in an approved Google Play external-link program.
7. **Physical hardware qualification (`device` evidence):** Require physical-device qualification on a 2-device baseline (one physical iPhone + one physical StrongBox ARM64 Android phone) before marking mobile features hardware-qualified on `ios` or `android` in `platforms.json`, covering APNs/FCM Doze wake, Secure Enclave/StrongBox `PresenceProof`, photo/camera/SAF EXIF stripping and permission revocation, Share process-death recovery, paired-host media preview, and cellular-to-Wi-Fi handoff.

## Alternatives

- Build iOS and Android in Flutter, React Native, or Kotlin Multiplatform Compose. Rejected under decision 0500 because iOS already ships native SwiftUI and each platform draws natively from shared data.
- Enable Material You dynamic colors. Rejected because wallpaper-derived palettes break `vapor-ui` status, provider, and project-slot contrast.
- Seal every FCM payload with a fresh per-push X-Wing ciphertext. Rejected because 1,120+ bytes of KEM ciphertext before base64 leaves tight headroom inside FCM's 4,096-byte cap.
- Gate the wrapping key on biometric unlock. Rejected because locked-screen FCM wakes must decrypt notification envelopes in the background before the person unlocks the phone.

## Consequences

- Android shares all session, replica, sync, and PQ TLS logic with macOS, iOS, and TUI through `vapor-app-core`.
- `platforms.json` distinguishes simulator/emulator compile checks from physical hardware (`device`) qualification.

### Open risks

- StrongBox and Class 3 biometrics are absent or buggy on some OEM Android devices; fallback to TEE and a guided `PresenceKey` re-enrollment flow after biometric invalidation are required.
- Self-hosted physical iPhone and Pixel CI runners require USB/provisioning maintenance and cannot run biometric prompts headlessly; keep `device` qualification decoupled from PR-blocking fast CI.
- JNA's bundled `libjnidispatch.so` must be verified for 16 KB ELF page alignment before Play Console upload, and enterprise MDM root CAs / Wi-Fi proxies must be tested with `vapor-tls`.
