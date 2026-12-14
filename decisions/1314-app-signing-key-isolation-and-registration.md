# 1314. Hardware-isolated app signing keys and registration proof for Forum work requests

## Status

proposed

## Context

Decision 1304 requires automatic work requests from Forum posts to carry a signature from a key registered by the Vapor app, and `forum.app-act.until-key` blocks automatic execution until the specification defines how that key is kept from local agents running as the same OS user.

Two distinct threats must be closed. First, a same-user agent can read the daemon's local token file and any unguarded software key file. Second, a same-user agent could use the local token file to register its own key as "the Vapor app", bypassing key isolation completely. At the same time, forcing a biometric prompt on every `steer` reply would create severe prompt fatigue, and requiring a physical USB FIDO2 key on every Linux laptop would make Forum controls unusable on machines without one.

## Decision

1. **Hardware-isolated non-exportable keys (no bare software keys):**
   - **macOS and iOS:** Store a non-exportable P-256 signing key in the Secure Enclave inside the Data Protection Keychain bound to Vapor's code-signed Team ID and Bundle ID under Hardened Runtime (library validation enabled, `get-task-allow` disabled).
   - **Windows:** Require a TPM-backed Windows Hello key (`KeyCredentialManager`) with key attestation and OS Secure-Desktop (`CredentialUIBroker`) user presence, or paired-device signing; bare per-user DPAPI software keys are refused.
   - **Linux:** Local software keys and D-Bus Secret Service keys are refused for automatic work requests. A Linux host accepts automatic work requests signed by a paired `vapor-device` mobile or macOS app key, a hardware TPM2 key with user presence, or a physical-touch FIDO2 key.
2. **Agent-proof key registration (local token and bare Windows peer-PID checks cannot register):**
   - `vapord` MUST NOT accept work-request public key registration authenticated only by the local token file or by Windows peer-PID Authenticode signature checks alone (because a same-UID agent process can inject into a non-PPL `Vapor.exe` via `CreateRemoteThread` or `WriteProcessMemory`).
   - On the same macOS host, `vapord` accepts key registration over its Unix domain socket only after verifying `LOCAL_PEERAUDITTOKEN` against Vapor.app's full designated code-signing requirement (Apple anchor, pinned Team ID, Bundle ID, `CS_RUNTIME`, library validation, and no `get-task-allow`, `disable-library-validation`, or `allow-dyld-environment-variables`). Unsigned contributor dev builds require an explicit opt-in dev flag and never authorize production hosts.
   - On the same Windows host, `vapord` requires TPM-backed Windows Hello key attestation (`KeyCredentialManager`) combined with an OS Secure-Desktop (`CredentialUIBroker`) user-presence ceremony before accepting local app-key registration.
   - Across hosts (including Linux, iOS, and Android), the app's work-request public key is published inside the signed `vapor-device` group record and verified through the device-group trust chain.
3. **Presence policy (`start` vs. timed `steer`):**
   - A `start` work request (which launches a new session and commits fuel) requires fresh `presence_verified` authentication by default (Touch ID, Face ID, Apple Watch, Windows Hello, or paired-phone approval), defeating both key theft and same-user Accessibility clickjacking.
   - A `steer` work request uses a timed unlocked presence window (default 10 minutes after one hardware presence check) so active back-and-forth steering does not prompt biometrics on every reply while still blocking unattended background Accessibility automation. A `steer` request MUST NEVER widen grants, raise permission modes, or add host paths.

## Alternatives

- Store a software Ed25519 key in `~/.config/vapor/` or macOS login Keychain without Secure Enclave isolation. Rejected because same-user agents can read or invoke it.
- Rely on peer-PID Authenticode signature verification alone on Windows. Rejected because standard Windows desktop processes lack Protected Process Light isolation against same-SID `CreateRemoteThread` injection.
- Require a fresh biometric modal on every single `steer` reply. Rejected because prompting 15 times an hour causes prompt fatigue and drives users to disable protection.
- Require a physical USB FIDO2 token on every Linux host without paired-phone delegation. Rejected because most Linux laptops lack an always-attached FIDO2 key while most users already carry a paired phone with Secure Enclave or StrongBox.

## Consequences

- Unblocks `forum.app-act.until-key` with an honest OS security model that closes both key theft and local-token key-registration spoofing.
- Linux hosts gain automatic Forum work requests immediately through paired iOS, Android, or macOS app keys.

### Open risks

- During an active 10-minute `steer` presence window on macOS, a same-user process granted macOS Accessibility permissions could drive UI controls to issue a `steer` within existing grants; Vapor warns when Accessibility is enabled and keeps `start` gated on fresh presence.
