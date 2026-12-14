# 2602. Model each WSL 2 distribution as a separate Linux host

## Status

proposed

## Context

The platform inventory lists WSL 2 (`wsl2`) with no qualified features. Developers on Windows often run Claude Code, Codex, and Antigravity inside WSL 2 Linux distributions where repositories and POSIX tools live on the Linux filesystem, while using a native Windows desktop app on the Windows side.

WSL 2 runs a separate Linux kernel inside a Hyper-V utility virtual machine. Windows `AF_UNIX` sockets cannot connect to Linux `AF_UNIX` sockets across the VM boundary, cross-filesystem I/O over 9P is slow and breaks SQLite WAL locking, and harnesses inside WSL 2 use Linux paths, Linux credentials, and Linux PTYs. Under Windows 11 `networkingMode=mirrored`, Windows and WSL 2 share `127.0.0.1` ports, so fixed default ports collide; under NAT mode, `localhostForwarding` breaks across multiple distributions. Separately, WSL 2 terminates idle distributions roughly 8 seconds after the last foreground process exits unless `systemd` or a Windows-side keep-alive handle holds the VM open.

## Decision

Treat each WSL 2 distribution running `vapord` as a separate Linux host with its own host identity, local store, harness pool, and trails. Never share a SQLite database file, Unix socket, or host identity between a Windows host and a WSL 2 distribution.

Connect the Windows desktop app to a WSL 2 host using the same authenticated host-pairing protocol used for any other host, preferring either Hyper-V `AF_VSOCK` / a Windows-managed `wsl.exe -d <distro>` keep-alive stdio bridge (which avoids loopback port collisions and keeps the paired VM alive without requiring manual `/etc/wsl.conf` edits) or authenticated ephemeral-port loopback HTTP and WebSocket (with the relay as fallback). Never expose an unauthenticated daemon listener across the Windows and WSL 2 boundary.

For headless background missions when the Windows desktop app is closed, document `systemd=true` in `/etc/wsl.conf` as the persistence contract; without it or a keep-alive handle, WSL 2 background work is scoped to active foreground shells.

## Alternatives

- Share one host identity and one database between Windows and WSL 2. Cross-VM SQLite WAL locking over 9P risks corruption, and Windows and Linux paths conflict inside one store.
- Bind a single fixed localhost port on both Windows and every WSL 2 distribution. Fails with address-in-use conflicts under mirrored networking and breaks multi-distro NAT forwarding.
- Require every user to edit `/etc/wsl.conf` manually before the Windows app can stay connected to WSL 2. Unnecessary friction when a Windows-managed bridge handle keeps the paired distribution alive.

## Consequences

- Existing Linux CLI, daemon, wrapper, and trail binaries run inside WSL 2 with distinct host labels in the Windows desktop app and zero path-translation hacks.
- Loopback and VM-bridge connections enforce the same cryptographic host authentication as remote connections.

### Open risks

- Users with multiple WSL 2 distributions still face cold-start latency when Windows reaps an unattached idle VM without `systemd`.
