# 0504. A fixed shell, and regions composed by the daemon from data

## Status

proposed

## Context

Vapor Browser's approval sheet and prompt are host-controlled security surfaces with fail-closed limits, and malleable layout must not reach them. Today the app has 14 named slots that plugins contribute to, composed by two engines whose rules differ, one in Swift and one in TypeScript. Released plugins emit the first node format, and plugin code runs only in the app and the terminal UI. The daemon holds harness credentials.

## Decision

The app has a fixed native shell: windows, the pane switcher, prompt composers, session approval and attention cards, fixed host origin and profile chrome around `web` and `browser` Field panel tabs (decision 1111), Settings, onboarding, and every screen that asks for approval, sign-in, permission, or confirmation (`ui.screens.fixed+2`). Neither `session.detail.attention_card` nor `composer.*` is a malleable region, and no view description reaches the fixed shell.

A region is a named place inside the shell whose content is a `ViewDescription` (`ui.view.document+3`) with a shipped default. Session rows retain declarative `0502` facet and action bindings on `session.row.{leading_visual, badges, trailing_actions, context_menu}` (`ui.region.session-row`), alongside non-security workspace and detail regions.

The daemon composes each region once, in a fixed order: the shipped default, then plugin data contributions, then the person's own copy. It composes from data only (`plugin.region.compose-data`). Current-protocol plugins use only the `data` and `process` tiers (decision 1808): `data` packages contribute `ViewDescription` fragments and bindings directly, `process` plugins answer through declared capabilities and facet rows, and the frozen v1 `.ts` node format is converted to `ViewDescription` in one place via `vapor-plugin-host` under `Profile::ComputeOnly` (`plugin.view.first-format`), with zero script engines linked into `Vapor.app`, `VaporIOS`, or `vapor-tui`.

Editing a shipped region or page makes the person's own copy, which a later release never overwrites. A person can always reset a region to its default from Settings or the CLI, which are fixed code.

## Alternatives

- Expose `session.detail.attention_card`, `composer.*`, or `web`/`browser` tab origin bars as malleable regions, or allow regions inside approval and sign-in screens. Rejected because a plugin or agent view could imitate, obscure, or spoof an approval card, prompt composer, or web origin.
- Run plugin code inside the daemon or link `TsPluginEngine` into native and terminal client binaries. Rejected because plugin code would sit beside credentials or enlarge client attack surfaces.
- Keep separate slot-composition engines per surface. Rejected because independent Swift and TypeScript engines drift and leave iOS without offline declarative composition.
- Break plugins that emit the first node format. Rejected because released v1 plugins would stop drawing.

## Consequences

- Security screens, approval cards, prompt composers, and `web`/`browser` tab origin and profile chrome change only by native app release.
- Session rows stay customizable through declarative `0502` facet and action bindings on `session.row.{leading_visual, badges, trailing_actions, context_menu}`.
- Only `vapor-plugin-host` runs legacy `.ts` view plugins under `Profile::ComputeOnly`; a legacy bridge call that misses its deadline or budget leaves its contribution out.
