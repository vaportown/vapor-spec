# 1708. Compute-only worker confinement and unified QuickJS hardening

## Status

proposed

## Context

Decision 1704 requires Mission JavaScript programs (`vapor-program`) to run inside an OS-confined single-mission worker verified from outside the worker before it receives any input, and `program.save.big-integer-refused` requires rejecting `BigInt` values. Today `vapor-os/src/sandbox.rs` implements only `Profile::NoNetwork` and `Profile::NetworkClient` for plugins (neither is compute-only or externally verified), and rejecting only `OP_push_bigint_*` bytecode opcodes would be trivially bypassed at runtime via `BigInt("...")` or `eval`/`Function`. Meanwhile, `vapor-app-core/src/ts_runtime.rs` also runs QuickJS-NG in-process without the same realm hardening.

## Decision

1. **Dedicated `Profile::ComputeOnly` with cross-platform external verification:**
   - Add `Profile::ComputeOnly` in `vapor-os::sandbox` denying all post-startup filesystem reads and writes, all network sockets (including loopback), and all process spawning (`fork`/`exec`), with `RLIMIT_CORE=0` and an outside wall-clock and CPU watchdog.
   - **Linux (>= 6.2):** Apply `PR_SET_NO_NEW_PRIVS`, an empty Landlock ruleset denying all filesystem access, and a minimal seccomp-bpf allowlist denying `openat`, `execve`, `mkdirat`, `unlinkat`, `getdents64`, and socket syscalls. Before sending the first step input, the parent daemon reads `/proc/<pid>/status` to verify `NoNewPrivs: 1` and `Seccomp: 2` and runs a one-time forbidden-operation startup probe (verifying `open("/")` and `socket(AF_INET)` fail with `EPERM`/`EACCES`).
   - **macOS:** Spawn the worker under a parent-controlled pure-computation Seatbelt profile denying filesystem, network, and `process-exec` after dynamic-linker startup, enforce memory limits via parent `proc_pid_rusage` polling (avoiding `RLIMIT_AS` conflicts with macOS dyld shared cache reservations), and run the same forbidden-operation startup probe before marking the worker ready.
   - **Windows:** Keep `program.windows.off` active until decision 2603's parent-verified `CREATE_SUSPENDED` LPAC worker passes `program.hostile-corpus` on `windows-2025` and `windows-11-arm`.
2. **Unified QuickJS realm hardening (closing runtime `BigInt` and `eval` bypasses):**
   - Refuse `BigInt` both statically at save time (AST/bytecode check) **and** at runtime by removing `BigInt` from the QuickJS realm (or building QuickJS without `CONFIG_BIGNUM`), and disable `eval` and `Function` construction post-compile (`Context::custom` without `Eval`), enforcing `JS_SetMemoryLimit`, deterministic operand-length fuel, and the outside watchdog.
   - Apply this same QuickJS realm hardening consistently across both `vapor-program` and `vapor-app-core`'s TypeScript lens runtime.

## Alternatives

- Scan only for `OP_push_bigint_*` bytecode opcodes at save time. Rejected because `BigInt("9".repeat(1e6))` or `eval` bypasses literal-only checks.
- Enforce `RLIMIT_AS` on macOS workers. Rejected because macOS dyld shared cache reserves gigabytes of virtual address space even for small RSS processes, causing spurious startup crashes.
- Reuse `Profile::NoNetwork` for program workers. Rejected because `NoNetwork` permits read access to package roots, which compute-only mission steps must never read.

## Consequences

- `vapor-program` workers have provable, externally verified compute-only isolation on macOS and Linux before receiving any mission data.
- `BigInt` and dynamic code evaluation cannot bypass deterministic metering at compile time or runtime.

### Open risks

- Apple has marked `sandbox-exec` deprecated; if a future macOS release removes it, an App Sandbox XPC helper (`com.apple.security.app-sandbox` with zero entitlements) will be required to preserve `program.unconfined.never`.
