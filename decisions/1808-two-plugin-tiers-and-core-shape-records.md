# 1808. Two plugin tiers and core shape records

## Status

proposed

## Context

Decision 0706 proposed a generic 12-capability relational record engine so any plugin could declare arbitrary SQLite tables, while decisions 0208, 0504, and 1802 specified three current-protocol plugin tiers (`data`, `process`, and `lens`) and placed a QuickJS and WebAssembly runtime (`TsPluginEngine`: `rquickjs`, `wasmi`, and `oxc_*`) inside `vapor-app-core`.

Arbitrary plugin-declared SQLite tables duplicate schema migration, hybrid-logical-clock column merging, full-text indexing, end-to-end sealed sync (decision 1404), and atomic kernel-`Decision` transactions (decisions 1505 and 1805), whereas the owner's `forum.format.sufficient` requirement already states that adding a new post `shape` and a `ViewDescription` covers new workflows without new storage formats. At the same time, linking `rquickjs`, `wasmi`, and `oxc_*` into `Vapor.app`, `VaporIOS`, and `vapor-tui` bloats client binaries and conflicts with mobile runtime rules, and exposing `session.detail.attention_card` or `composer.*` as malleable `0504` regions lets contributed views crowd or imitate approval controls and prompt composers.

## Decision

1. **Core Field shape-record store and `@vapor/forum` as a `data` `.vpkg` package (superseding 0706):**
   - Keep `space`, `post` (typed by `shape`), and `relation` storage, HLC column merging, search hooks, and atomic kernel-`Decision` transactions in core Rust (`vapor-store`, `vapor-app-core`, and `vapord`) as the always-available core Field shape-record store (`field.store.without-forum`).
   - Ship `@vapor/forum`'s built-in post shapes, workspace pages, and Field widget templates as an editable, disable-able first-party `data` `.vpkg` package (`forum.plugin.removable+2`), retiring `forum.plugin.data-only` and `forum.plugin.capabilities-shared`.
   - Narrow `plugin.records.declared+2` and retire `plugin.records.namespace`: `data` `.vpkg` packages declare post shapes over the core `space`, `post`, and `relation` store, `ViewDescription`s, rules, and static named query and action bindings rather than arbitrary plugin-namespaced SQLite tables.
2. **Two current-protocol plugin tiers (`data` and `process`) and host-only `ComputeOnly` legacy TypeScript bridge:**
   - Reduce current-protocol plugins from three tiers (`data`, `process`, and `lens`) to two tiers (`data` and `process`) (`plugin.sandbox.default+2`), retiring the imperative `lens` IPC tier. All interface contributions from `data` and `process` plugins arrive as declarative `ViewDescription` documents and facet rows.
   - Move `TsPluginEngine` (`rquickjs`, `wasmi`, and `oxc_*`) out of client builds (`Vapor.app`, `VaporIOS`, and `vapor-tui`) into `vapor-plugin-host`, confined under decision 1708 `Profile::ComputeOnly` strictly as the frozen v1 `.ts` compatibility bridge (`plugin.view.first-format`). Preserve `SurfaceCore` package-staging APIs in `vapor-app-core` for declarative `.vpkg` packages on desktop and mobile.
3. **Pruned shell security boundaries and retained `session.row.*` bindings:**
   - Prune `session.detail.attention_card` and `composer.*` out of malleable `0504` regions so approval and attention cards and prompt composers remain strictly in fixed native shell code (`ui.screens.fixed+2`), and require unmistakable fixed host origin and profile chrome around `1111` `web` and `browser` Field panel tabs (`field.tab.origin-chrome`).
   - Retain declarative `0502` facet and action bindings on `session.row.{leading_visual, badges, trailing_actions, context_menu}` (`ui.region.session-row`).

## Alternatives

- Build a generic 12-capability arbitrary-table record engine in `vapor-store` and `vapor-app-core` (decision 0706). Rejected because arbitrary tables bypass core shape validation, sealed column sync, and atomic kernel-`Decision` transactions while solving a problem post shapes already handle.
- Keep the `lens` tier and embed QuickJS and WebAssembly inside `Vapor.app`, `VaporIOS`, and `vapor-tui`. Rejected because declarative `ViewDescription` bindings replace imperative view functions offline and on iOS without shipping script engines in client binaries.
- Keep `session.detail.attention_card` and `composer.*` as malleable regions. Rejected because approval cards and prompt input are security-critical surfaces where injected layout or misleading labels could spoof consent or prompt dispatch.

## Consequences

- `vapord` and offline `vapor-app-core` share one core `space`, `post`, and `relation` store used by Forum, Field views, and `1311`/`1312` apps even when `@vapor/forum` is disabled.
- Client binaries (`Vapor.app`, `VaporIOS`, and `vapor-tui`) link zero JavaScript or WebAssembly interpreter crates, while released v1 `.ts` plugins continue drawing on desktop hosts through `vapor-plugin-host` under `Profile::ComputeOnly`.
- Session rows remain extensible through declarative `session.row.*` facet and action bindings without exposing approval cards, prompt composers, or `web`/`browser` tab origin chrome to view overrides.
