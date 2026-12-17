# Platform coverage

spec[platform.tier.one-table]
Vapor MUST keep one central matrix of features and platforms, with the evidence for each qualified capability and the requested coverage that still needs a check.
- status: accepted
- source: owner 2026-12-10
- applies: spec, core, tui, mac, windows, linux, ios, android, browser, web
- evidence: test


## Local controls, paired hosts and Rex

The Mac menu controls idle sleep on the Mac running Vapor. The Linux and Windows terminal footers control the machine running that terminal process. Closing the process releases its request. The display can still turn off. A paired phone reading Sessions does not acquire a sleep request on either device. The [platform inventory](../platforms.json) records the released Mac control and the separately exercised terminal targets.

The host CLI reads power, CPU, memory, disk and network counters on the machine where it runs. Missing hardware readings are unavailable. A remote session can overlap a host reading only when both records belong to that host and cover the same time. The CLI and terminal can display local information before Rex is installed. Creating or reattaching a managed Rex pane requires a usable Rex server and a qualified connection to it. [Host measurements](https://github.com/vaportown/vapor/blob/6cff9e75b83bfde6ad79ceac1004c0aed05bc064/docs/host-health.md)

Mac onboarding offers installation of Rex. Rex distributes Mac and iOS clients and Linux and Windows servers. The Windows desktop client requires enrollment in the vendor alpha. The Linux desktop client is in development. These are separate from the availability of Vapor's terminal and desktop apps. [Rex installation](https://www.superlogical.com/rex/docs/installation)

## Desktop, subsystem, and Windows host parity

spec[platform.desktop.native-toolkit]
Each desktop app MUST render vapor-ui tokens and view descriptions with its platform's native UI toolkit and accessibility tree.
- status: proposed
- source: decisions/2600-windows-desktop-app-and-packaging.md
- applies: ui, mac, windows, linux
- evidence: test

spec[platform.desktop.appearance-modes]
A desktop app MUST follow the operating system's light, dark, and high-contrast appearance preferences and map them to the four vapor-ui appearance modes without requiring a restart.
- status: proposed
- source: decisions/2600-windows-desktop-app-and-packaging.md
- applies: ui, mac, windows, linux
- evidence: test

spec[platform.desktop.tray-optional]
When a desktop environment does not provide a system tray host, the desktop app MUST start and keep every session and needs-you action available from its main window and system notifications.
- status: proposed
- source: decisions/2601-linux-desktop-app-and-packaging.md
- applies: ui, windows, linux
- evidence: test

spec[platform.desktop.portal-files]
A sandboxed desktop app MUST open and save files through the operating system's file picker portal and MUST NOT require unrestricted access to the person's home folder to attach files or open an app design.
- status: proposed
- source: decisions/2601-linux-desktop-app-and-packaging.md
- applies: ui, linux
- evidence: test

spec[platform.subsystem.separate-host]
A Linux subsystem running on a Windows machine MUST operate as a separate host with its own host identity, local store, and harness pool, and MUST NOT share a database file with a Windows host.
- status: proposed
- source: decisions/2602-wsl2-as-a-separate-linux-host.md
- applies: core, windows, linux
- evidence: test
- critical: yes

spec[platform.subsystem.authenticated-loopback]
A daemon running in a Linux subsystem on Windows MUST require the same host authentication over loopback connections as over any network connection.
- status: proposed
- source: decisions/2602-wsl2-as-a-separate-linux-host.md
- applies: core, windows, linux
- evidence: test
- critical: yes

spec[platform.windows.tree-cleanup]
On Windows, Vapor MUST attach each wrapped session to a Job Object that terminates the session's entire process tree when the session ends or the wrapper exits, and MUST restore the host console mode and codepage on exit or interrupt.
- status: proposed
- source: decisions/2603-windows-host-conpty-service-ipc-and-lpac.md
- applies: core, windows
- evidence: test

spec[platform.windows.interactive-service]
On Windows, the managed local daemon service MUST run in the person's interactive logon session as a per-user logon schedule without requiring administrator privileges, and MUST NOT install as a Session 0 Windows Service.
- status: proposed
- source: decisions/2603-windows-host-conpty-service-ipc-and-lpac.md
- applies: core, windows
- evidence: test

spec[platform.windows.local-ipc]
On Windows, local daemon IPC MUST bind an OS-assigned ephemeral loopback port, publish its port, bearer token, process id, and start time in an owner-only file that refuses reparse points and AppContainer access, obtain caller process ids with creation-time ancestry checks, and verify server identity before sending requests.
- status: proposed
- source: decisions/2603-windows-host-conpty-service-ipc-and-lpac.md
- applies: core, windows
- evidence: test
- critical: yes

spec[platform.windows.lpac-sandbox]
On Windows, confined helpers MUST run in a Less Privileged AppContainer with zero network capabilities, Win32k system calls disabled, dynamic code prohibited, and a single-process Job Object, verified from outside the process before it resumes or receives input.
- status: proposed
- source: decisions/2603-windows-host-conpty-service-ipc-and-lpac.md
- applies: core, plugins, windows
- evidence: test
- critical: yes

## Mobile hardware qualification

spec[platform.mobile.device-evidence]
A mobile feature on iOS or Android MUST NOT be marked hardware-qualified from simulator, emulator, or store-processing checks alone; the platform inventory MUST record physical-device evidence naming the device model, OS version, build commit, and verified checks.
- status: proposed
- source: decisions/2604-android-native-app-and-mobile-qualification.md
- applies: spec, ios, android
- evidence: test

## Cross-platform browser and remote browser view

spec[view.browser.profile-isolated+2]
Vapor Browser MUST isolate each persistent profile's cookies, storage, cache, and passkeys from other profiles and the system browser on macOS, Windows, and Linux. It MUST disable OS autofill and password managers, route all passkey operations through the profile's bridge, and reserve creation and silent sign-in for the top-level page.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: browser, mac, windows, linux
- evidence: test
- critical: yes

spec[view.browser.delegated-sign-in]
The passkey bridge MAY serve a direct child of the top-level page only with verified origins and that page's explicit permission for WebAuthn sign-in. It MUST show both origins, require the person's explicit approval each time, and withhold the response if either document or its permission changes.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: browser, mac, windows, linux
- evidence: test
- critical: yes

spec[view.browser.links-ephemeral]
Reading a saved link through Vapor Browser MUST run in an ephemeral browser session that sends no signed-in profile cookies and persists no browsing state.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: browser, core, mac, windows, linux
- evidence: test
- critical: yes

spec[view.browser.native-ui-suppressed]
While a Vapor Browser tab is unattended or remotely controlled, Vapor Browser MUST suppress native script dialogs, context menus, permission prompts, and OS file pickers, forwarding required prompts to the controlling viewer or failing closed.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: browser, mac, windows, linux
- evidence: test
- critical: yes

spec[view.remote.biometric-presence+2]
Opening or taking control of a remote browser view MUST require a host-issued single-use challenge and a fresh biometric or OS user-verified presence proof binding the host, viewer, target kind and id, mode, and a domain-separated transport digest (`StillsKemTranscriptDigest` on inner-sealed stills sessions or `WebRtcDtlsFingerprint` on WebRTC sessions).
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: core, browser, mac, windows, linux, ios, android
- evidence: test
- critical: yes

spec[view.remote.stills-sealed]
JPEG or WebP stills and viewer input carried on the stills rung MUST be encrypted end to end between the viewer and the host browser with authenticated 256-bit encryption derived from a per-view hybrid post-quantum key exchange, binding view id, challenge, direction, and monotonic sequence number so carriers cannot read or replay frames, and viewer-to-host input frames MUST be delivered reliably in order without drop-oldest eviction.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: core, browser, mac, windows, linux, ios, android
- evidence: test
- critical: yes

spec[view.remote.input-confined]
Remote input injected into a host browser tab MUST NOT activate the host application, move the host's key window, read or write the host's clipboard, trigger host menu shortcuts or key bindings, or reach the host's active input method, and MUST end immediately on local takeover or host UI watchdog timeout.
- status: proposed
- source: decisions/2605-cross-platform-browser-and-remote-view.md
- applies: browser, mac, windows, linux
- evidence: test
- critical: yes
