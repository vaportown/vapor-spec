# 0509. Choose a shortcut for each desktop

## Status

proposed

## Context

A global shortcut can take a paste command away from the app where someone is typing. [Google Docs](https://support.google.com/docs/answer/179738) uses Command-Shift-V on Mac and Control-Shift-V on Windows and Linux to paste without formatting.

## Decision

Use the [desktop launcher shortcut](../behaviour/onboarding.md#menu-bar-system-tray-and-shortcut) from the platform key map in `vapor-ui` when the device has no saved preference. Adding Shift to a familiar Space shortcut leaves other launchers’ defaults available. On Linux, the [GlobalShortcuts portal](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.GlobalShortcuts.html) can assign a different shortcut.

Store a chosen key code, modifiers, and display string or an explicit off setting on that device. Preserve the choice across updates. Ask before taking a paste shortcut. Restore default clears the override after registration succeeds.

Apply a change without restarting. If registration fails, keep the last working shortcut and show the failure in Settings. When no shortcut works, show how to open Vapor from the menu bar or system tray and change the shortcut in Settings. Onboarding can finish either way.

## Alternatives

- [Alfred](https://www.alfredapp.com/help/getting-started/first-5-minutes/) and [Raycast](https://manual.raycast.com/settings) both use Option-Space on Mac. Sharing those keys could open the wrong app.
- [Spotlight](https://support.apple.com/en-us/102650) uses Command-Space. [Windows](https://support.microsoft.com/en-us/accessibility/windows/keyboard-shortcuts-in-windows) uses Alt-Space for the active window menu, and [KRunner](https://docs.kde.org/stable_kf6/en/plasma-desktop/plasma-desktop/krunner.html) uses it on KDE Plasma.
- Syncing one binding across devices could replace a shortcut that works with one the desktop reserves.

## Consequences

Onboarding and shortcut hints follow the working binding. Another app can use the same keys even when registration succeeds, so Settings lets people change or turn off the shortcut. This decision leaves mobile apps and the terminal out of global shortcut registration.
