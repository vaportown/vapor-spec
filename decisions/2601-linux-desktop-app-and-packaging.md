# 2601. Linux desktop app uses GTK4 and libadwaita in Rust with native packages primary

## Status

proposed

## Context

Decision 0500 requires native drawing from shared `vapor-ui` data. On Linux, Vapor already ships the CLI, daemon, session wrapper, and terminal UI in Rust and compile-checks WebKitGTK 6.0 for native browser embedding.

Linux desktop environments vary across Wayland compositors, X11 sessions, and system tray availability. Modern desktop integration relies on XDG Desktop Portals for file picking, URI opening, background execution, and light, dark, and high-contrast preferences. GTK4 removed `GtkStatusIcon` and cannot link GTK3 indicator libraries in the same process. Making Flatpak the primary distribution for a host-process coding-agent desktop app would force a separate sandbox-to-host IPC protocol, fight host worktree and terminal launching, and still require native packages for `vapor` and `vapord`.

## Decision

Build the Linux desktop app in Rust using GTK4 and libadwaita (`gtk4-rs`), linking `vapor-app-core` and the `vapor-ui` Rust token crate directly with no FFI layer. Target Wayland first with automatic X11 fallback through GDK4, and drive Field, Session, and Forum screens from `vapor-app-core` view projections rather than hand-coding parallel screens per OS.

Use `AdwStyleManager` and XDG Desktop Portals for system appearance (light, dark, and high-contrast), native file picking (`GtkFileDialog`), URI opening (`GtkUriLauncher`), and background permissions. Implement the optional system tray icon over D-Bus using the StatusNotifierItem protocol. When no `org.kde.StatusNotifierWatcher` is present (such as stock GNOME), start normally and keep all session and needs-you controls accessible from the main window and desktop notifications.

Distribute the Linux desktop app alongside `vapor` and `vapord` primarily as native `.deb` and `.rpm` packages (and standalone archives) using distro GTK4 and libadwaita runtimes so `SO_PEERCRED`, host worktree access, and local daemon IPC work directly. When an optional Flatpak build is shipped, never request unrestricted home-directory access and never mount `~/.local/state/vapor`; connect the Flatpak app to `vapord` over the same authenticated loopback HTTP and pairing-token protocol used for WSL 2 (decision 2602).

## Alternatives

- Ship Flatpak as the sole primary desktop format with a custom `$XDG_RUNTIME_DIR` Unix-socket token handshake. Rejected because PID namespaces break `SO_PEERCRED`, host coding-agent launching fights the sandbox, and native packages are already required for `vapor` and `vapord`.
- Build the Linux app in Qt 6 (C++/QML) or a custom GPU Rust toolkit (`iced` / `gpui`). Rejected because Qt adds a second toolchain while Vapor Browser targets WebKitGTK 6.0, and custom GPU toolkits violate decision 0500.
- Ship AppImage as the primary format. Rejected due to fragile GTK4/libadwaita/WebKitGTK bundling and FUSE friction.

## Consequences

- Linux desktop shares Rust types directly with `vapor-app-core` and `vapor-ui` with zero FFI overhead.
- Native `.deb`/`.rpm` installs integrate cleanly with `vapord` and host terminals, while optional Flatpak builds reuse the standard authenticated loopback pairing protocol instead of inventing a one-off socket auth scheme.

### Open risks

- Wayland portal support (`GlobalShortcuts`, `Background`, `Secret`) varies across GNOME, KDE Plasma, COSMIC, and wlroots compositors.
- Stock GNOME hides StatusNotifierItem tray icons unless the user installs an AppIndicator extension.
