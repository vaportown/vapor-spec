# 0508. Onboarding is one flow with a daemon-held record

## Status

proposed

## Context

No first-run flow or flag exists today. The Mac app shows first-run states inside its harness pane when no daemon answers or the daemon is old. The owner wants the CLI and the app to open the same onboarding flow, in the full app window, ending at the menu bar. Hosts that already run Vapor must not see the flow after an upgrade. Scripts, agents, and session commands must keep working.

## Decision

One flow definition in vapor-ui, drawn by the app and by the terminal UI. The daemon holds the progress record, so the CLI and the app agree on the current step. When no current daemon answers, the app keeps a provisional record and shows a Connect screen that starts or installs one. Connect is a precondition, not a step of onboarding: Add Harnesses stays the first step, as the owner wrote. The two records reconcile when a daemon answers. A host that already has a harness when the flow ships is treated as done.

Bare `vapor` and `vapor setup` open the flow until it is done or skipped. A command that starts a session, or that runs without a terminal, never opens it and is never delayed by it.

## Alternatives

- A flag in the app's preferences alone. The CLI could not see it.
- A flow in the app only. Linux and remote installs would get nothing.
- Block every command until onboarding finishes. Scripts and agents would hang.
- Require the daemon before the app shows anything. An install of the app first would open on an error.

## Consequences

- Two renderings of one flow, and a small reconcile rule.
- Today's first-run states in the harness pane become the Connect screen and the Add Harnesses step.
- Limiting onboarding to bare `vapor` and `vapor setup` narrows the owner's "the cli should open up with the same onboarding flow as the app". The owner decides.
