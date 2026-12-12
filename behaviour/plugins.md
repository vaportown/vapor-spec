# Plugins

A plugin extends Vapor by observing events, deciding at named decision points, and providing named capabilities, and it declares all three in one manifest. Plugin code always runs outside Vapor's own processes, so a package that holds only data, such as Vapor Forum, can do everything other plugins can do without running code inside Vapor.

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

Vapor Forum is the first package built this way. `forum.plugin.data-only` and `forum.plugin.capabilities-shared` hold it to what every plugin gets.

spec[plugin.records.declared]
A plugin MAY declare records, queries, and actions that Vapor runs for it without plugin code.
- status: proposed
- source: decisions/0208-plugin-code-runs-out-of-process.md
- applies: core, plugins, forum
- evidence: test

spec[plugin.records.namespace]
Vapor MUST keep a plugin's declared records, queries, and actions inside the plugin's own namespace.
- status: proposed
- source: decisions/0208-plugin-code-runs-out-of-process.md
- applies: core, plugins, forum
- evidence: test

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
- source: decisions/0207-plugins-observe-decide-provide.md
- applies: core, plugins, ui
- evidence: test

spec[plugin.decide.deadline]
If a plugin does not answer a decision point before its deadline, Vapor MUST continue with the built-in answer, and MUST deny when the decision point protects a permission.
- status: proposed
- source: decisions/0207-plugins-observe-decide-provide.md
- applies: core, plugins
- evidence: test, budget
- critical: yes

spec[plugin.trigger.proposed]
A trigger that a plugin proposes MUST stay disabled until a person enables it, and from then on it MUST belong to that person.
- status: proposed
- source: decisions/0207-plugins-observe-decide-provide.md
- applies: core, plugins
- evidence: test
- critical: yes
- note: Keeping a plugin's triggers off until a person enables them narrows the flexibility the owner asks for in `plugin.trigger.seam`. The owner decides.

## Permissions

spec[plugin.permission.scopes]
A plugin MUST be able to do only what the person granted it.
- status: proposed
- source: decisions/0207-plugins-observe-decide-provide.md
- applies: core, plugins
- evidence: test
- critical: yes

spec[plugin.permission.never-silent]
Vapor MUST NOT let a plugin read trails or answer notifications unless the person approved that permission by name.
- status: proposed
- source: decisions/0207-plugins-observe-decide-provide.md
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

Plugins speak one protocol in three tiers: data, process, and lens. In the first vocabulary they advise at hook points and answer named queries. Released plugins of the earlier format keep today's dispatcher and sandbox default, and Vapor shows each plugin that runs unconfined.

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

spec[plugin.sandbox.default]
Vapor MUST run plugins of the current protocol, the commands that rules run, the lens host, and the program worker inside a sandbox, and MUST show every plugin that runs unconfined as unconfined.
- status: proposed
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- applies: core, plugins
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
