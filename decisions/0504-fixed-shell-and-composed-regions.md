# 0504. A fixed shell, and regions composed by the daemon from data

## Status

proposed

## Context

Vapor Browser's approval sheet and prompt are host-controlled security surfaces with fail-closed limits, and malleable layout must not reach them. Today the app has 14 named slots that plugins contribute to, composed by two engines whose rules differ, one in Swift and one in TypeScript. Released plugins emit the first node format, and plugin code runs only in the app and the terminal UI. The daemon holds harness credentials.

## Decision

The app has a fixed shell: windows, the pane switcher, the session composer, Settings, onboarding, and every screen that asks for approval, sign-in, permission, or confirmation. No view description reaches the shell. A region is a named place inside the shell whose content is a view description with a shipped default. The 14 slot ids become the first region ids.

The daemon composes each region once, in a fixed order: the shipped default, then plugin contributions, then the person's own copy. It composes from data only. A lens runs in a sandboxed lens host process and hands the daemon a fragment of elements, and a worker plugin answers through its declared capability. The first node format stays frozen and is converted to view descriptions in one place.

Editing a shipped region or page makes the person's own copy, which a later release never overwrites. A person can always reset a region to its default from Settings or the CLI, which are fixed code.

## Alternatives

- Regions inside approval and sign-in screens. A plugin or agent could imitate or hide a prompt.
- Run plugin code inside the daemon. One less process, and plugin code beside the credentials.
- Keep composition in each surface. Three engines that already disagree, and no composition for the phone without plugin code on it.
- Break plugins that emit the first node format. Released plugins would stop drawing.

## Consequences

- Security screens change only by release.
- One more process to supervise, with a budget for a lens call. A lens that misses its limits leaves its contribution out.
- The Mac app carries the old composition path for one compatibility window, for older daemons.
