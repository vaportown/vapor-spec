# 0509. Choose a shortcut for each desktop

## Status

proposed

## Context

A global shortcut can take a paste command away from the app where someone is typing. [Google Docs](https://support.google.com/docs/answer/179738) uses Command-Shift-V on Mac and Control-Shift-V on Windows and Linux to paste without formatting.

## Decision

[Let the person choose a shortcut](../behaviour/onboarding.md#menu-bar-system-tray-and-shortcut) on each desktop. Until then, open Vapor from the menu bar or system tray. Keep saved shortcuts and the choice to turn the shortcut off across updates.

On Mac, suggest Option-Space alongside the recorder. Mention that another app may use it. On Windows and Linux, let the person choose keys that suit their desktop. On Linux, the [GlobalShortcuts portal](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.GlobalShortcuts.html) can assign a different shortcut.

Ask before taking a paste shortcut. Apply a change without restarting. If registration fails, keep the last working shortcut and show the failure. Offer the recorder and a way to open Vapor with a click. Onboarding can finish either way.

## Alternatives

- Register Option-Space automatically. [Alfred](https://www.alfredapp.com/help/getting-started/first-5-minutes/) and [Raycast](https://manual.raycast.com/settings) both use it on Mac. [Gemini](https://gemini.google/desktop/) uses it for mini chat and Option-Shift-Space for full chat.
- Use Control-Shift-Space. [JetBrains’ Mac key map](https://github.com/JetBrains/intellij-community/blob/master/platform/platform-resources/src/keymaps/Mac%20OS%20X%2010.5%2B.xml) uses it for smart completion. [Visual Studio Code](https://code.visualstudio.com/docs/reference/default-keybindings) uses it for parameter hints on Windows and Linux.
- Use Alt-Space on Windows and Linux. [Windows](https://support.microsoft.com/en-us/accessibility/windows/keyboard-shortcuts-in-windows) uses it for the active window menu, and [KRunner](https://docs.kde.org/stable_kf6/en/plasma-desktop/plasma-desktop/krunner.html) uses it on KDE Plasma.

## Consequences

A successful registration can share keys with another app. Onboarding and the prompt show the shortcut when it works. Settings lets the person change or turn it off. Mobile apps and the terminal do not register a desktop shortcut.
