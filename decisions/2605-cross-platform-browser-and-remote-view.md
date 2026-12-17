# 2605. Cross-platform Vapor Browser isolation, passkeys, and stills-first remote browser view

## Status

proposed

## Context

For the [launch milestone](../MVP.md), the accepted `view.browser.embedded` requirement takes precedence over the transport order proposed here. The embedded Mac and iOS viewers use WebRTC. Stills can provide a fallback.

Vapor Browser ships on macOS (`WKWebView`) with per-profile storage isolation, a profile-scoped passkey bridge, a Rust CTAP hybrid phone-passkey worker, and a native handoff footer. Expanding to Windows (`WebView2`) and Linux (`WebKitGTK 6.0`) surfaces divergent engine behavior: `WebView2` calls OS-global Windows Hello for WebAuthn and lacks a native file-chooser event, while `WebKitGTK 6.0` lacks complete native WebAuthn, requires `bwrap` sandboxing (which Ubuntu 24.04 AppArmor blocks without a profile and Flatpak replaces with its native sandbox), and GTK4 removed public synthetic `GdkEvent` injection.

At the same time, a person on a phone or second computer needs to watch and control a Vapor Browser tab or sign-in handoff remotely. Maintaining both a cross-platform WebRTC H.264 stack (`str0m` + TURN + per-OS hardware encode/decode + per-OS `CryptoProvider` because `scripts/verify-repo.sh` bans `str0m-rust-crypto`/`aws-lc-rs`) and an inner-sealed `StillsBody` fallback duplicates the entire transport stack for a workload (sign-in handoffs, OAuth popups, 2FA codes, and crisp UI text) where adaptive stills are sharper, simpler, and work through every firewall. Today `crates/vapor-view/src/wire.rs` leaves `StillsBody` uninhabited and caps `MAX_KEY_BYTES` at 160 bytes (too small for 1,216-byte X-Wing keys).

## Decision

1. **Cross-platform profile, core, and passkey parity:**
   - Extract engine-independent browser core logic (`Snapshot`, epoch validation, permission policy, passkey store, local RPC/MCP server) into a shared Rust crate so macOS (`WKWebView`), Windows (`WebView2`), and Linux (`WebKitGTK 6.0`) remain thin native engine shims.
   - Isolate each persistent profile in its own `UserDataFolder` on Windows and its own `WebKitNetworkSession` data and cache directories on Linux, with OS autofill and password managers disabled. Run `links` reading in ephemeral browser sessions that send no signed-in cookies and persist no state.
   - Require process sandboxing on Linux: `.deb`/`.rpm` packages ship an AppArmor profile for `bwrap`, and optional Flatpak builds use Flatpak's native WebKitGTK sandbox (never silently disabling sandboxing).
   - Route all passkey operations through the profile's bridge. Keep its passkey store and phone worker separate from OS autofill on macOS, Windows, and Linux. Reserve registration and sign-in without a prompt for the top-level page.
   - A site may [delegate WebAuthn sign-in](https://www.w3.org/TR/webauthn-3/#sctn-iframe-guidance) to an embedded service. Verify the caller is a direct child of the top-level page. Check both secure origins and the top-level page's explicit permission for `publickey-credentials-get`. If the engine cannot establish these facts, refuse the request.
   - [Show the person both origins](https://www.w3.org/TR/webauthn-3/#sctn-cross-origin-use) and the relying party. Require the person's explicit approval for each embedded sign-in. Validate the relying party against the caller. For different origins, sign the caller's origin with `crossOrigin` set to true and include the top-level origin in `topOrigin`. Recheck both documents and permission before releasing the result.
   - Suppress native script dialogs, context menus, permission prompts, and OS file pickers while a tab is unattended or remotely controlled (using CDP `Page.setInterceptFileChooserDialog` on Windows and GTK signals on Linux), pinning the handoff footer natively outside web content.
2. **Stills-first universal remote browser view (`vapor-view`) with inner-sealed `StillsBody`:**
   - Make **inner-sealed `StillsBody`** (adaptive dirty-rect/FPS JPEG/WebP stills plus reliable ordered input over opaque `ViewEnvelope` payloads) the **universal v1 remote browser transport across all host and viewer platforms** (macOS, iOS, Android, Windows, and Linux). Because `StillsBody` is end-to-end encrypted at the application layer, it works identically over Cloud Relay or a direct LAN path when devices share a local network, uses one crypto stack (`ring` + `fips203`), and requires zero TURN servers or per-OS WebRTC crypto providers. Keep the existing Apple `str0m` + `VideoToolbox` H.264 WebRTC rung as a gated Phase 1b upgrade on Apple devices (once physical iPhone `str0m-apple-crypto` is verified) for smoother scrolling and video, while Windows and Linux remain stills-first until field metrics justify native WebRTC crypto providers.
   - Authenticate every view end-to-end with single-use 32-byte challenges, fresh biometric or OS user-verified `PresenceProof` signatures over a domain-separated `TransportDigest` enum (`StillsKemTranscriptDigest(sha256)` on `StillsBody` sessions, or `WebRtcDtlsFingerprint(sha256)` on Phase 1b WebRTC sessions, never assuming a DTLS fingerprint exists in stills mode and never silently downgrading when biometric hardware is absent), and host-pinned `host_open_statement` signatures.
   - Raise/separate X-Wing key limits in `vapor-view/src/wire.rs` (currently `MAX_KEY_BYTES = 160`) and seal `StillsBody` with directional `AES-256-GCM` keys derived via `HKDF-SHA-256` from a per-view hybrid X-Wing (`X25519` + `ML-KEM-768`) key exchange bound into `view.open`. Bind `view_id`, `challenge_hash`, direction, and strictly monotonic `seq` in GCM AAD and reject replayed frames.
   - Distinguish backpressure by direction: **host -> viewer pixel stills** allow strictly increasing `seq` with gaps (`seq > last_seq`) and relay drop-oldest backpressure (512 KiB max frame, per-session rate limits), whereas **viewer -> host input events** MUST be delivered reliably in order and MUST NEVER drop-oldest (preventing stuck modifier keys on dropped key-up events).
   - Scope every remote view to one `Target` (`Tab`, `Handoff`, or `Presentation`), enforce host-side idle and absolute timeouts, and end control immediately on local-person interaction.
3. **Host platform strategy and phased rollout:**
   - **Phase 1 (macOS host <-> iOS viewer):** Close the macOS host gates (wire `RemoteViewApplication` resend guard, isolate `inputContext` and bypass `interpretKeyEvents:` to block host IME and `DefaultKeyBinding.dict`, add an off-main-thread watchdog for `presentsAsKey`, reset `focusKind` on `blur`, reject invisible on-screen windows `B3`, and qualify locked-screen `B1` snapshot capture) and ship the iOS `StillsBody` viewer with Face ID `PresenceProof`.
   - **Phase 2 (Android and macOS viewers):** Share touch-to-pointer/scroll mapping and `StillsBody` decryption in `vapor-app-core`.
   - **Phase 3 (Windows host and viewer):** Use CDP `Input.*` (focus-free, bypasses `SendInput` and OS IME) and CDP `Page.startScreencast` over inner-sealed `StillsBody`.
   - **Phase 4 (Linux host and viewer):** Capture via `webkit_web_view_get_snapshot` over inner-sealed `StillsBody`; for trusted remote input (`event.isTrusted === true` without leaking `navigator.webdriver = true` to anti-bot checks) into Linux tabs, require a mapped surface during active interactive control (or qualify a lightweight private Wayland surface) rather than untrusted DOM events or WebDriver modes that expose automation flags. Track host and viewer readiness separately in `platforms.json` as `browser-remote-host` and `browser-remote-viewer`.

## Alternatives

- Restrict all passkeys to the top-level page. This blocks sites that run a sign-in service inside an authorized frame, even when the person can approve it.
- Trust any frame with the service's origin. A sibling from the same service might lack permission.
- Ship `str0m` WebRTC H.264 as the mandatory v1 path across all 5 platforms. Rejected because it requires TURN infrastructure, per-OS hardware H.264 encode/decode pipelines, and new Windows/Linux `str0m` crypto providers for text-heavy sign-in UI where stills are sharper and simpler.
- Send unsealed JPEG stills inside `ViewEnvelope`. Rejected because local carriers and relay helpers could read rendered page contents and typed credentials.
- Apply drop-oldest backpressure to viewer-to-host input frames. Rejected because dropping a key-up or pointer-up event leaves modifiers or drags stuck on the host.
- Build a headless Wayland compositor + `libei` for Linux hidden-tab input before testing `WebKitAutomationSession`. Rejected as unnecessary complexity if WebKit's own automation session suffices.

## Consequences

- Remote browser viewing and touch/type control ship across every platform on one crypto stack and one transport with zero relay visibility into pixels or keystrokes.
- Remote cross-network sign-ins cannot use Bluetooth-proximity CTAP hybrid QR passkeys and must surface a clear notice offering profile-saved passkeys, TOTP/codes, or emailed links without weakening FIDO2 proximity guarantees.

### Open risks

- Physical Mac locked-screen `WKWebView.takeSnapshot` behavior has not yet been measured on hardware.
- WebView2 CDP APIs (`Page.setInterceptFileChooserDialog`, `Page.startScreencast`) can drift across Edge Evergreen auto-updates and require continuous canary checks.
- Linux `WebKitAutomationSession` trusted-input behavior on hidden `WebKitGTK 6.0` tabs requires a C qualification probe before Phase 4 implementation begins.
