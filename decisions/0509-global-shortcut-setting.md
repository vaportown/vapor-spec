# 0509. The global shortcut is a per-device desktop setting with visible fallback

## Status

proposed

## Context

`Command-Shift-V` opens Vapor from the macOS menu bar, while Windows and Linux desktop surfaces use a system-tray or status-notifier item with platform modifier conventions (`Ctrl-Shift-V`), and some Linux Wayland sessions restrict global shortcuts behind the XDG GlobalShortcuts portal. When registration fails silently, the person cannot tell why the shortcut did nothing. Mobile surfaces (iOS and Android) have no system-wide tray shortcut.

## Decision

Each desktop app (macOS, Windows, and Linux) stores its global shortcut binding in device-local preferences: a key code, modifiers, and display string, or an explicit `"none"`. The default per platform lives in `vapor-ui`'s key map (`Command-Shift-V` on macOS, `Ctrl-Shift-V` on Windows and Linux), and the app registers from the stored binding and rebinds without a restart. Settings shows a shortcut recorder with `"Restore default"` and `"None"`. When registration fails or the desktop environment forbids global shortcuts without portal consent, Settings and onboarding report why and offer the shortcut control or system-tray click without blocking onboarding.

## Alternatives

- Store the binding in the daemon's synced configuration. Modifier keys and desktop-environment support are device-specific.
- Fail silently when a conflict or Wayland compositor refuses registration. Leaves the shortcut broken with no explanation.

## Consequences

- A shared shortcut-recorder contract across macOS, Windows, and Linux desktop surfaces, skipped cleanly on iOS, Android, and TUI.
- Platform defaults live in `vapor-ui` key maps so onboarding copy and docs read one source.
