# Onboarding

Onboarding is the first run of Vapor across the CLI, desktop apps on macOS, Windows, and Linux, and mobile apps on iOS and Android. On hosts and desktop apps it adds harnesses, shows the default routing, and ends at the menu bar or system-tray item and its shortcut where the platform provides one; on mobile surfaces it pairs with or signs in to an existing host.

## First run

The first install on a desktop opens the full app window, and the CLI opens the same flow.

spec[onboarding.first-run.window]
When Vapor is first installed on a Mac, onboarding MUST open in the full Mac app window and MUST NOT open in the menu bar.
- status: accepted
- source: owner 2026-12-07
- applies: mac
- evidence: test, journey

spec[onboarding.first-run.cli]
When Vapor is first installed, the CLI MUST open the same onboarding flow as the app.
- status: accepted
- source: owner 2026-12-07
- applies: core, tui, mac, windows, linux
- evidence: test, journey

spec[onboarding.commands.never-delayed]
Onboarding MUST NOT open from, or delay, a command that starts a session or that runs without a terminal.
- status: proposed
- source: decisions/0508-onboarding-one-flow-daemon-record.md
- applies: core
- evidence: test
- critical: yes
- note: The owner asks that the CLI "open up with the same onboarding flow as the app" on first install. Keeping onboarding to bare `vapor` and `vapor setup` narrows which commands open it, and the owner decides.

spec[onboarding.upgrade.complete]
A host that already has a harness when onboarding first ships MUST be treated as having completed it.
- status: proposed
- source: decisions/0508-onboarding-one-flow-daemon-record.md
- applies: core
- evidence: test

spec[onboarding.platform.surfaces]
Desktop surfaces on macOS, Windows, and Linux MUST run the shared vapor-ui onboarding flow in a full window reconciled with the local or paired daemon through that platform's service manager, while mobile surfaces on iOS and Android MUST onboard by pairing with or signing in to an existing host without requiring a local daemon.
- status: proposed
- source: decisions/0508-onboarding-one-flow-daemon-record.md
- applies: core, ui, mac, windows, linux, ios, android, tui
- evidence: test, journey

## Add Harnesses

The first step adds harnesses, grouped by provider as `harness.provider.grouping` requires. The second step is Setup Routing, which shows the default routing configuration: `routing.config.visible`. When no current daemon answers, the app shows a screen that starts or installs one before onboarding begins; that screen is not a step of onboarding.

spec[onboarding.harness.first]
The first step of onboarding MUST be Add Harnesses.
- status: accepted
- source: owner 2026-12-07
- applies: mac, windows, linux, tui
- evidence: test, journey

spec[onboarding.harness.several]
Add Harnesses MUST let a person add more than one harness for a provider that supports several.
- status: accepted
- source: owner 2026-12-07
- applies: mac, windows, linux, tui
- evidence: test

## Menu bar, system tray, and shortcut

On desktop platforms with a menu bar or system-tray item, the flow ends by showing that item and teaching the shortcut that opens it.

spec[onboarding.end.menu-bar]
On a Mac, onboarding MUST end by showing the menu bar item and teaching the shortcut that opens it.
- status: accepted
- source: owner 2026-12-07
- applies: mac
- evidence: test, journey

spec[onboarding.shortcut.default+2]
The default shortcut that opens Vapor on a desktop MUST leave Paste Special and Paste without formatting available in other apps.
- status: accepted
- source: owner 2026-12-15
- applies: mac, windows, linux
- evidence: test

spec[onboarding.shortcut.launcher]
With no saved preference, Vapor SHOULD request Option-Shift-Space on macOS and Alt-Shift-Space on Windows and Linux where the desktop supports global shortcuts.
- status: proposed
- source: decisions/0509-global-shortcut-setting.md
- applies: mac, windows, linux
- evidence: test

spec[onboarding.shortcut.setting]
Settings MUST let a person change the shortcut that opens Vapor.
- status: accepted
- source: owner 2026-12-07
- applies: mac, windows, linux
- evidence: test, journey

spec[onboarding.shortcut.failure+2]
Desktop surfaces that offer a menu bar or system-tray item MUST store the global shortcut per device from vapor-ui's platform default, and if the shortcut cannot be registered or the desktop environment restricts global shortcuts, the app MUST report why and offer the shortcut control or tray click without blocking onboarding.
- status: proposed
- source: decisions/0509-global-shortcut-setting.md
- applies: mac, windows, linux
- evidence: test
