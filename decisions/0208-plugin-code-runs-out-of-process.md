# 0208. Plugin code runs out of process

## Status

proposed

## Context

Today's TypeScript view plugins run in an interpreter inside the Mac app. Vapor Forum is the testbed for a plugin with its own interface, and it must work on the phone, offline, where no second process can host plugin code. Forum is a package of declarations: tables, queries, actions, and views.

## Decision

No plugin code runs in the daemon, in a Vapor app, in the terminal UI, or on mobile devices. Current-protocol plugins use two tiers (decision 1808): `data` `.vpkg` packages with zero executable code, and `process` plugins (including workers and MCP servers) that run out of process inside the OS plugin sandbox. For released v1 `.ts` view plugins, `TsPluginEngine` (`rquickjs`, `wasmi`, and `oxc_*`) lives only in `vapor-plugin-host` on the host under decision 1708 `Profile::ComputeOnly`, never inside `Vapor.app`, `VaporIOS`, or `vapor-tui`, while `vapor-app-core` retains `SurfaceCore` package-staging APIs for declarative `.vpkg` packages.

A `data` package declares post shapes over the core `space`, `post`, and `relation` shape-record store, `ViewDescription`s, rules, and static named query and action bindings rather than arbitrary plugin-namespaced SQLite tables (`plugin.records.declared+2`). Core Rust (`vapor-store` and `vapor-app-core`) runs the shape-record store and atomic kernel-`Decision` transactions on hosts and offline mobile devices, while `@vapor/forum` ships its built-in shapes, workspace pages, and Field widget templates as a disable-able first-party `data` `.vpkg` package (`forum.plugin.removable+2`).

## Alternatives

- A generic arbitrary-table record engine per plugin namespace (decision 0706). Superseded by decision 1808 because core shape records (`space`, `post` with `shape`, and `relation`) cover custom post shapes without duplicating sealed sync or atomic `Decision` transactions.
- Script or WebAssembly view functions inside client processes (`Vapor.app`, `VaporIOS`, or `vapor-tui`), or a separate current-protocol `lens` tier. Rejected because faults and interpreter attack surface would land in client processes and iOS cannot execute dynamic plugin code; declarative `ViewDescription` documents need no code.
- Forum storage as a host-only worker process. Rejected because offline mobile replicas could not apply `space`, `post`, or `relation` operations locally.

## Consequences

The out-of-process isolation rule has no exception, and client binaries carry zero JS or WASM plugin engines. Released v1 `.ts` plugins keep working on desktop hosts through `vapor-plugin-host` under `Profile::ComputeOnly`, while current-protocol UI extensions ship as declarative `ViewDescription` data in `.vpkg` packages.
