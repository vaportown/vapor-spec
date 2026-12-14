# Plugins

A plugin extends Vapor in one of two current-protocol tiers: a `data` `.vpkg` package with zero executable code (declaring post shapes over core shape records, view descriptions, rules, and static bindings) or a sandboxed out-of-process `process` plugin (advising at hook points, answering named queries, or running workers and MCP servers). Plugin code always runs outside Vapor's own daemon and client processes.

## Isolation

spec[plugin.isolation.out-of-process]
Plugin code MUST run outside the daemon's process and outside every Vapor app's process.
- status: proposed
- source: decisions/0208-plugin-code-runs-out-of-process.md
- applies: core, plugins, mac, ios
- evidence: test
- critical: yes

spec[plugin.isolation.sandbox+2]
Plugin code that runs outside Vapor's processes MUST run inside a sandbox, except a released plugin of the earlier format that ran unconfined before, which Vapor MUST show as unconfined.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[plugin.ui.data-only]
A plugin MUST contribute interface only as data that each Vapor interface draws.
- status: proposed
- source: decisions/0208-plugin-code-runs-out-of-process.md
- applies: core, plugins, ui
- evidence: test

## Records

Data `.vpkg` packages, including `@vapor/forum`, extend the core `space`, `post`, and `relation` shape-record store with declared post shapes, view descriptions, rules, and static query and action bindings rather than arbitrary relational tables (decision 1808).

spec[plugin.records.declared+2]
A data package MAY declare post shapes over the core shape-record store, view descriptions, rules, and static named query and action bindings that Vapor runs without plugin code, and MUST NOT declare arbitrary relational tables.
- status: proposed
- source: decisions/1808-two-plugin-tiers-and-core-shape-records.md
- applies: core, plugins, forum, ui
- evidence: test

spec[plugin.records.namespace]
Vapor MUST keep a plugin's declared records, queries, and actions inside the plugin's own namespace.
- status: retired
- source: decisions/1808-two-plugin-tiers-and-core-shape-records.md
- applies: core, plugins, forum
- evidence: test
- replaced-by: plugin.records.declared
- note: Retired by decision 1808; data packages declare post shapes and view descriptions over core shape records rather than per-plugin SQLite table namespaces.

## Capabilities, decisions, and triggers

The owner asks for a plugin seam designed "in light of triggers" that is "very flexible".

spec[plugin.trigger.seam]
A plugin MUST be able to take part in triggers: to observe the events that triggers match and to provide triggers of its own.
- status: accepted
- source: owner 2026-12-07
- applies: core, plugins
- evidence: test

spec[plugin.capability.query]
A plugin MUST be able to provide a named query that a view binds to, and Vapor MUST obtain its result only by asking the plugin through the plugin protocol.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins, ui
- evidence: test

spec[plugin.hook.deadline+2]
If a plugin does not answer a hook point before its deadline, Vapor MUST continue with the built-in answer, and MUST deny when the hook point protects a permission.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test, budget
- critical: yes
- was: plugin.decide.deadline

spec[plugin.trigger.proposed]
A trigger that a plugin proposes MUST stay disabled until a person enables it, and from then on it MUST belong to that person.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test
- critical: yes
- note: Keeping a plugin's triggers off until a person enables them narrows the flexibility the owner asks for in `plugin.trigger.seam`. The owner decides.

## Permissions

spec[plugin.permission.scopes]
A plugin MUST be able to do only what the person granted it.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[plugin.permission.never-silent]
Vapor MUST NOT let a plugin read trails or answer notifications unless the person approved that permission by name.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test
- critical: yes

## Released plugins

spec[plugin.compat.released-manifests]
A plugin written for a released version MUST receive the same payload bytes, sent the same way, for each event it subscribes to.
- status: proposed
- source: decisions/0209-released-readers-keep-todays-broadcast.md
- applies: core, plugins
- evidence: test
- critical: yes
- note: `naming.compat.plugin-names` covers plugins that use retired names. This statement covers the payload and how it arrives.

## Plugins on the substrate

Current-protocol plugins speak one protocol in two tiers: `data` and `process` (decision 1808). In the first vocabulary, `process` plugins advise at hook points and answer named queries, while `data` `.vpkg` packages contribute post shapes, view descriptions, rules, and static bindings. Released v1 TypeScript view plugins run only in `vapor-plugin-host` under `Profile::ComputeOnly`, keeping script and WebAssembly plugin engines out of client binaries while `vapor-app-core` retains declarative `.vpkg` package staging. Released process plugins of the earlier format keep their dispatcher and sandbox default, and Vapor shows each plugin that runs unconfined.

spec[plugin.observe.effects-only]
A plugin MUST act on Vapor only by returning answers at hook points, rows of queries, or, once available, effects, which Vapor carries out and records.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test

spec[plugin.hook.scoped-provider]
The provider of a hook point MUST be chosen by the nearest scope that names one.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
- evidence: test

spec[plugin.sandbox.default+2]
Current-protocol plugins MUST use only the `data` and `process` tiers, and native and terminal surfaces MUST NOT embed script or WebAssembly plugin engines. Vapor MUST run `process` plugins, rule commands, program workers, and the host-side `ComputeOnly` legacy TypeScript bridge inside a sandbox, and MUST mark any unconfined legacy plugin as unconfined.
- status: proposed
- source: decisions/1808-two-plugin-tiers-and-core-shape-records.md
- applies: core, plugins, mac, ios, tui
- evidence: test
- critical: yes

## Publishing apps and workflows

A declaration can request capabilities. The person grants them separately on each installation.

spec[plugin.package.authored]
An app or workflow package MUST contain only declared authored inputs and MUST NOT include installation data, credentials, granted permissions, or records from the Field.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: plugins, core, web
- evidence: test
- critical: yes

spec[plugin.package.preview]
Before publication, the publisher MUST be able to inspect the exact files, capabilities, and digest of the proposed package. A change of bytes MUST invalidate that review.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: plugins, core, web
- evidence: test

spec[plugin.package.local-binding]
Each installation MUST supply its own bindings and grants. A revision requesting broader permissions MUST wait for a new grant before exercising them.
- status: proposed
- source: decisions/1310-work-views-and-reusable-definitions.md
- applies: plugins, core
- evidence: test
- critical: yes
