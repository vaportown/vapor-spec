# 0508. Onboarding is one cross-platform flow reconciled with the host

## Status

proposed

## Context

Desktop and terminal surfaces across macOS, Windows, and Linux share the same first-run steps (Add Harnesses, Setup Routing, and the menu bar or system-tray shortcut where present), while mobile companions on iOS and Android connect to an existing host rather than running a local daemon. Hosts that already run Vapor must not see onboarding after an upgrade, and scripts, agents, and session commands must never block on first-run screens.

## Decision

One onboarding flow definition in `vapor-ui`, rendered natively across desktop windows (macOS, Windows, and Linux) and the terminal UI. On a host, the daemon holds the progress record so the CLI and desktop app agree on the current step. When no current daemon answers on macOS, Windows, or Linux, the desktop app keeps a provisional record and shows a Connect screen that starts or configures the daemon through that platform's service mechanism (`launchd` on macOS, Windows user service or paired WSL 2 host on Windows, `systemd --user` or D-Bus activation on Linux) without assuming macOS-only paths. Connect is a precondition, not a step of onboarding: Add Harnesses stays the first step, followed by Setup Routing. Mobile surfaces on iOS and Android onboard by signing in or pairing with an existing host rather than starting a local daemon. A host that already has a harness when the flow ships is treated as complete.

Bare `vapor` and `vapor setup` open the flow until it is done or skipped. A command that starts a session, or that runs without a terminal, never opens it and is never delayed by it.

## Alternatives

- A flag in one desktop app's preferences alone. The CLI and paired surfaces could not see it.
- Assume macOS `launchd` and menu bar chrome everywhere. Breaks Windows, Linux, iOS, and Android onboarding.
- Block every command until onboarding finishes. Scripts and agents would hang.

## Consequences

- Shared `vapor-ui` step definitions across macOS, Windows, Linux, and TUI, with host-pairing onboarding on iOS and Android.
- Limiting CLI onboarding to bare `vapor` and `vapor setup` narrows the owner's "the cli should open up with the same onboarding flow as the app". The owner decides.
