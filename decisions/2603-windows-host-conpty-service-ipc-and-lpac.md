# 2603. Windows host parity via bundled OpenConsole ConPTY, logon schedules, loopback IPC, and LPAC confinement

## Status

proposed

## Context

Windows x86-64 already has early runtime qualification for the CLI, daemon, terminal UI, keep-awake footer, host health, and routing, while the interactive PTY wrapper, managed daemon service, local IPC, plugin sandbox, and ARM64 Windows (`windows-arm`) remain unbuilt.

Windows introduces four OS-specific constraints. First, `portable-pty` child termination kills only the immediate child, stranding grandchild processes, and inbox `conhost.exe` varies across Windows builds and can strip `OSC 7501` frames. Second, Windows Services run in Session 0 isolation, breaking interactive ConPTY sessions, per-user AppData paths, and Credential Manager/DPAPI access, and requiring administrator elevation. Third, adding a separate Windows Named Pipe transport alongside `vapord`'s existing loopback HTTP/WS server duplicates framing, ACLs, and squatting/impersonation defenses when `vapord` already needs `GetExtendedTcpTable` + `GetProcessTimes` for loopback attribution. Fourth, Windows confinement must be applied by the parent at process creation time, and standard AppContainer leaves `ALL APPLICATION PACKAGES` (`S-1-15-2-1`) readable.

## Decision

1. **Interactive PTY wrapper (`wrapper`):** Keep `portable-pty` on ConPTY and bundle Microsoft's MIT-licensed `conpty.dll` and `OpenConsole.exe` (`Microsoft.Windows.Console.ConPTY`) so `OSC 7501` and VT passthrough are uniform across Windows builds instead of relying on inbox `conhost.exe`. Implement Win32 console raw mode, UTF-8 codepages (`65001`), and `SetConsoleCtrlHandler` restoration in `vapor-os`, attach every wrapped session to a per-session Win32 Job Object (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`), enforce writer-drop -> job-terminate -> output-drain -> `ClosePseudoConsole` ordering, and implement owner-only NTFS DACLs with reparse-point refusal (`FILE_FLAG_OPEN_REPARSE_POINT`) in `vapor-os::private_file`.
2. **Managed local daemon service (`service`):** Manage `vapord` as a per-user Windows logon schedule (`\Vapor\vapord` with `LogonTrigger` and `TASK_LOGON_INTERACTIVE_TOKEN`, requiring no administrator elevation), never as a Session 0 Windows Service. Configure `ExecutionTimeLimit = PT0S`, `DisallowStartIfOnBatteries = false`, `StopIfGoingOnBatteries = false`, and `MultipleInstancesPolicy = Parallel`, and use a `--wait-pid <old_pid>` handoff during idle self-restarts.
3. **Unified local IPC and peer attribution (`vapor-os::peer`):** Unify Windows local IPC on `vapord`'s loopback HTTP/WS listener bound to an OS-assigned ephemeral port (`127.0.0.1:0`), atomically publishing `{port, token, pid, start_time}` in a `%LOCALAPPDATA%\Vapor\` discovery file with an owner-only NTFS DACL (`FILE_FLAG_OPEN_REPARSE_POINT`, denying `ALL APPLICATION PACKAGES`/LPAC). Clients verify server identity (PID + image path + creation time or mutual HMAC over the owner-only token) before sending requests, eliminating the need for a second Named Pipe transport. Attribute callers via `GetExtendedTcpTable` and `NtQueryInformationProcess`, verifying `GetProcessTimes(parent).creation_time <= GetProcessTimes(child).creation_time` at every ancestry hop to defeat PID reuse.
4. **Windows confinement (`sandbox`, staged path to lift `program.windows.off`):** Confine Windows plugins, rule commands, lens hosts, and future program workers using parent-spawned Less Privileged AppContainer (`PROCESS_CREATION_ALL_APPLICATION_PACKAGES_OPT_OUT`) with zero network capabilities, explicit `PROC_THREAD_ATTRIBUTE_HANDLE_LIST` inheritance, `WIN32K_SYSTEM_CALL_DISABLE_ALWAYS_ON`, `PROHIBIT_DYNAMIC_CODE_ALWAYS_ON`, `CHILD_PROCESS_CREATION_RESTRICTED_ALWAYS_ON`, and a single-process Job Object (`ACTIVE_PROCESS = 1`, `PROCESS_TIME`, `JOB_MEMORY`, `UILIMIT_ALL`). Statically link the MSVC CRT (`+crt-static`, zero non-System32 DLLs, zero `user32`/`gdi32` imports) for confined helpers and grant read+execute only on the helper binary to its LPAC SID. Verify the LPAC token, mitigations, and Job Object externally while `CREATE_SUSPENDED` before calling `ResumeThread`. Keep `spec[program.windows.off]` active until the LPAC program worker passes `spec[program.hostile-corpus]` on `windows-2025` and `windows-11-arm`.
5. **ARM64 Windows (`windows-arm`):** Build and qualify natively on GitHub-hosted `windows-11-arm` runners (`aarch64-pc-windows-msvc`) with LLVM on `PATH` for `ring 0.17` assembly builds.

## Alternatives

- Add a separate Windows Named Pipe IPC transport alongside loopback HTTP/WS. Rejected because ephemeral-port loopback HTTP with an owner-only DACL discovery file and `GetExtendedTcpTable` achieves the same security with one transport shared across Windows, WSL 2, and browser RPC.
- Depend on inbox `conhost.exe` for ConPTY VT passthrough. Rejected because older Windows builds strip `OSC 7501` frames unpredictably.
- Install `vapord` as a Windows SCM Service. Rejected because Session 0 breaks interactive sessions, Credential Manager access, and non-admin installs.
- Use standard AppContainer without `ALL_APPLICATION_PACKAGES_OPT_OUT`. Rejected because `S-1-15-2-1` leaves too many host files and registry keys readable.

## Consequences

- Windows local IPC, WSL 2, and browser RPC share one authenticated HTTP/WS transport with zero Named Pipe maintenance surface.
- Bundled `OpenConsole.exe`/`conpty.dll` eliminates inbox `conhost.exe` VT passthrough variance.
- `program.windows.off` remains enforced until real LPAC hostile-corpus evidence lands on both x86-64 and ARM64 Windows.

### Open risks

- Enterprise AV/EDR hooks that inject DLLs into child processes can fail or crash under `Win32kDisable` + ACG + LPAC and must be tested early before lifting `program.windows.off`.
- Requiring LLVM/clang-cl on `windows-11-arm` runners for `ring 0.17` is sensitive to runner image changes and should be pinned cleanly in CI.
