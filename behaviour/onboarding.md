# Onboarding

Onboarding is the first run of Vapor, the same flow from the CLI and the Mac app. It adds harnesses, shows the default routing, and ends at the menu bar and its shortcut.

## First run

The first install opens the full Mac app window, and the CLI opens the same flow.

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
- applies: core, tui, mac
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

## Add Harnesses

The first step adds harnesses, grouped by provider as `harness.provider.grouping` requires. The second step is Setup Routing, which shows the default routing configuration: `routing.config.visible`. When no current daemon answers, the app shows a screen that starts or installs one before onboarding begins; that screen is not a step of onboarding.

spec[onboarding.harness.first]
The first step of onboarding MUST be Add Harnesses.
- status: accepted
- source: owner 2026-12-07
- applies: mac, tui
- evidence: test, journey

spec[onboarding.harness.several]
Add Harnesses MUST let a person add more than one harness for a provider that supports several.
- status: accepted
- source: owner 2026-12-07
- applies: mac, tui
- evidence: test

## Menu bar and shortcut

The flow ends by showing the menu bar item and teaching the shortcut that opens it.

spec[onboarding.end.menu-bar]
On a Mac, onboarding MUST end by showing the menu bar item and teaching the shortcut that opens it.
- status: accepted
- source: owner 2026-12-07
- applies: mac
- evidence: test, journey

spec[onboarding.shortcut.default]
The default shortcut that opens Vapor from the menu bar MUST be Command-Shift-V.
- status: accepted
- source: owner 2026-12-07
- applies: mac
- evidence: test

spec[onboarding.shortcut.setting]
Settings MUST let a person change the shortcut that opens Vapor.
- status: accepted
- source: owner 2026-12-07
- applies: mac
- evidence: test, journey

spec[onboarding.shortcut.failure]
If the shortcut cannot be registered, the app MUST say so and offer the control that changes it.
- status: proposed
- source: decisions/0509-global-shortcut-setting.md
- applies: mac
- evidence: test
