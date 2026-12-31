# vapor-ui

vapor-ui is the shared interface of every Vapor surface: tokens, component contracts, view descriptions, and registries of named queries and actions, which each surface draws with its own native toolkit. These statements cover what the surfaces, the daemon, plugins, and the relay rely on.

Sharing components lets the apps reuse their design. [Decision 0513](../decisions/0513-built-in-session-and-mission-layouts.md) retires the separate plan to let agents and people redesign Vapor while using it.

## The framework

Every surface takes the same shared data and draws it natively.

spec[ui.surfaces.shared]
Every Vapor surface, including the menu bar, the Mac app, the terminal UI, the iOS app, Vapor Browser, and the surfaces of later Vapor products, MUST take its tokens and shared components from vapor-ui.
- status: accepted
- source: owner 2026-12-07
- applies: ui, mac, ios, tui, browser, music
- evidence: test
- note: Checked by a test in each repository that its manifest depends on vapor-ui and that its literal count does not rise. Vapor Music is MIT, so its editor carries a copy of the MIT token stylesheet pinned to a vapor-ui commit, and its test compares the copy with the pin. Owner 2026-12-18, on Vapor, Vapor Browser, and Vapor Music: "make sure we have a good system for sharing ui across these 3 desktop apps".

spec[ui.seam.data]
Surfaces MUST share tokens, component contracts, view descriptions, and registries as data, and each surface MUST draw them with its own native toolkit.
- status: proposed
- source: decisions/0500-vapor-ui-shared-data-native-drawing.md
- applies: ui, mac, ios, tui, browser
- evidence: test

spec[ui.tokens.single-source]
The `vapor-ui` token source and zero-dependency generator MUST define all four appearances, the `linen` and `fjord` panel palettes, viewport thresholds, and key maps. Tokens MUST include all 11 chrome and overflow-provider colour roles with `index256` and `ansi16` terminal fallbacks, plus the `ui`, `reading`, and `code` typeface roles.
- status: proposed
- source: decisions/0500-vapor-ui-shared-data-native-drawing.md
- applies: ui, core, tui, mac, ios, browser, web
- evidence: test

spec[ui.catalog.daemon-version+2]
Each local store writer, on a host daemon or an offline device, MUST validate view descriptions against its compiled-in zero-I/O catalog. A writer MUST NOT accept a catalog from a caller, surface, or peer.
- status: proposed
- source: decisions/0500-vapor-ui-shared-data-native-drawing.md
- applies: core, ui, ios
- evidence: test
- critical: yes

spec[ui.design.shared-language]
Vapor Browser MUST draw its own browser controls with the same tokens, glyphs, and component variants as the other Vapor surfaces.
- status: proposed
- source: decisions/0500-vapor-ui-shared-data-native-drawing.md
- applies: browser, ui
- evidence: test
- note: Owner: vapor-ui should "bring the design language of vapor-browser more in line with vapor". Using the same tokens, glyphs, and variants goes further than that and waits on the owner.

spec[ui.layout.built-in]
Vapor MUST use built-in layouts for sessions and missions, without personal row layouts or generated panels. Agents MUST NOT be able to redesign Vapor’s interface.
- status: accepted
- source: owner 2026-12-31
- applies: core, ui, mac, ios, tui
- evidence: test, journey

spec[ui.compose.layouts]
vapor-ui MUST let a person or an agent compose catalog components into dashboards, control panels, infinite canvases, and other layouts around agentic work.
- status: retired
- replaced-by: ui.layout.built-in
- source: owner 2026-12-07
- applies: ui, core, mac, ios, tui
- evidence: test, journey
- note: Owner: "simple ergonomic interfaces for flexibly composing the standard library UI components for rendering dashboards/control panels/infinite canvases/whatever we ultimately imagine". `field.grid.no-overlap` may narrow this for Field views.

## Components

Each shared component has one contract in the catalog, and the catalog only grows.

spec[ui.component.revisit]
Every component, layout, and interaction that a Vapor surface draws MUST be revisited as part of vapor-ui.
- status: retired
- source: owner 2026-12-07
- applies: ui, mac, ios, tui, browser
- evidence: none
- note: Retired because the owner calls this "an opportunity" and no check can show it was met.

spec[ui.component.contract]
Every shared component MUST have a contract that states its props, children, events, sizes for each size class, terminal form, fallback, and accessibility role.
- status: proposed
- source: decisions/0501-component-contracts-and-gallery.md
- applies: ui
- evidence: test

spec[ui.component.additive]
The props of a component MUST only grow, and an incompatible redesign MUST take a new component name.
- status: proposed
- source: decisions/0501-component-contracts-and-gallery.md
- applies: ui
- evidence: test

spec[needs-you.mark.single]
Every surface MUST show needs you with the same glyph and the same colour token.
- status: proposed
- source: decisions/0501-component-contracts-and-gallery.md
- applies: ui, mac, ios, tui, browser
- evidence: test

spec[ui.glyphs.no-raw-pua]
Tokens and view descriptions MUST identify icons by named semantic glyph IDs and MUST NOT contain raw Unicode Private Use Area codepoints. Session art facets MUST keep a non-ASCII `fallback_glyph` for released apps while adding semantic `glyph_id` additively across clients and the relay.
- status: proposed
- source: decisions/0501-component-contracts-and-gallery.md
- applies: ui, core, tui, mac, ios, browser, web
- evidence: test
- note: Keeps sync.facets.typed-fields compatible with released v1 apps while surfaces render semantic glyph IDs.

## View descriptions

Packages can describe their own content as data. Validation and fallback rules apply to those descriptions.

spec[ui.view.document+3]
Every region, record inspector, Field view, and app interface MUST be one view description contributed by a person, a definition, or a data package. It MUST hold catalog components, zero or more named query bindings with literal or host-bound arguments, a layout per size class, and optional actions.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: ui, core
- evidence: test

spec[ui.view.no-code]
A view description MUST NOT contain code, expressions, or query language text.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: ui, core, plugins
- evidence: test
- critical: yes

spec[ui.view.strict-write]
The daemon MUST refuse a write that fails validation, and MUST return every error with a code, a path, and a message.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: core, ui
- evidence: test

spec[ui.view.budgets]
The daemon MUST refuse a view description that exceeds the catalog's budgets for widgets, elements, nesting, queries, or size.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: core, ui
- evidence: test
- critical: yes

spec[ui.view.tolerant-draw]
When a surface meets a component it does not know, it MUST draw the component's fallback or a placeholder, and MUST draw the rest of the view.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: mac, ios, tui, browser
- evidence: test

spec[ui.view.newer-read-only]
When a surface meets a view description whose schema version is newer than it knows, it MUST show the view read-only and say that an update is needed.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: mac, ios, tui, browser
- evidence: test

spec[ui.view.operations]
Every change to a view description MUST be a batch of typed operations against a stated revision, applied atomically as one new revision.
- status: proposed
- source: decisions/0502-view-descriptions-and-typed-operations.md
- applies: core, ui
- evidence: test

## Retired layout proposals

The following entries record the proposal to edit the app through a conversation.

spec[ui.region.redesign]
An agent MAY change how the app is laid out while a person uses it.
- status: retired
- replaced-by: ui.layout.built-in
- source: owner 2026-12-07
- applies: core, ui, mac, ios, tui
- evidence: test, journey
- note: Owner: "an agent can redesign how the app itself is laid out, while you use it." The proposed limits are `ui.proposal.default` and `ui.screens.fixed`.

spec[ui.edit.token-required]
The daemon MUST refuse a view edit that carries no token Vapor issued.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test
- critical: yes

spec[ui.edit.origin-from-token+2]
The daemon MUST record a view edit's origin from verified ingress credentials rather than the caller's claim. A person origin requires either a same-host local token whose peer process lies outside every session's process tree, or an isolated paired-surface or device credential.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test
- critical: yes

spec[ui.proposal.default]
An edit from a caller that holds a session or plugin token MUST enter as a proposal unless the person has turned on live edits for that view.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test
- critical: yes
- note: Turning agent edits into proposals by default narrows `ui.region.redesign`. The owner decides.
- note: These apply to the person's regions and Field layouts; a mission's own views change under its evolve setting (decision 1804).

spec[ui.proposal.person-applies+2]
The daemon MUST refuse to apply a proposal, turn on live edits, reset a region or page, or delete a view unless the caller authenticates as the person through a peer-verified local token outside every session's process tree or an isolated paired-surface or device credential.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0503-agent-edits-are-proposals.md
- applies: core
- evidence: test
- critical: yes
- note: Same-host session subprocesses cannot escalate by dropping `VAPOR_SESSION_TOKEN` and reading `local-token`, while Flatpak, WSL 2, and remote paired surfaces authenticate through their isolated paired credentials without same-host peer-PID lookup.

## Fixed controls

spec[ui.screens.fixed+2]
Approval and attention cards, prompt composers, sign-in, permission, confirmation, onboarding, and Settings MUST be drawn by fixed native shell code. They MUST NOT be exposed as malleable regions or altered by a view description.
- status: proposed
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: mac, ios, tui, browser
- evidence: test
- critical: yes
- was: ui.host-surface.fixed

spec[ui.region.reset]
A person MUST be able to restore any region to its shipped default from a control that no view description can change.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[ui.copy.own]
Editing a shipped region or page MUST make the person's own copy, and a later release MUST NOT overwrite that copy.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: core, ui
- evidence: test

spec[ui.local.origin-check+2]
Every view route and `/v2/subscriptions` upgrade MUST reject any browser `Origin` header or `Sec-Fetch-Site` value other than `none` across all transports. Transport `Host` checks MUST require the bound loopback host and port on loopback TCP, allow absent or loopback `Host` on Unix sockets, and require authenticated relay framing.
- status: proposed
- source: decisions/0506-live-socket-for-subscriptions.md
- applies: core
- evidence: test
- critical: yes

## Queries, live data, and the relay

Views read data only through named queries. Each query has a data class that decides whether its result may leave the host.

spec[ui.query.named]
A view MUST read data only through named queries with typed arguments from the registry.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: core, ui, plugins
- evidence: test

spec[ui.query.live]
A subscription MUST deliver a snapshot and then ordered changes, and MUST deliver a fresh snapshot when the subscriber falls behind.
- status: proposed
- source: decisions/0506-live-socket-for-subscriptions.md
- applies: core
- evidence: test

spec[ui.query.one-socket+2]
Every live named-query subscription MUST multiplex over `/v2/subscriptions`, authenticated once at upgrade by principal token with narrowing-only per-subscription `grant_id` and immediate in-stream eviction upon revocation. The socket MUST support in-place `Update` resubscription for scrolling viewports without blanking cells, and offline replicas MUST return `OfflineHostRequired` for host-only queries.
- status: proposed
- source: decisions/0506-live-socket-for-subscriptions.md
- applies: core, ui, trail-ui, mac, ios, tui
- evidence: test
- critical: yes

spec[ui.query.local-class]
A query classed as local MUST NOT be served through the relay.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: core, web
- evidence: test
- critical: yes

spec[ui.query.owner-class]
A query classed as owner MUST be served through the relay only to a device that the person signed in.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: core, web
- evidence: test
- critical: yes

spec[ui.query.content-class]
A query classed as content MUST be served through the relay only while trail content relay is on.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: core, web
- evidence: test
- critical: yes

spec[ui.relay.typed]
Through the relay, query results, live changes, and view descriptions MUST be serialized through their typed public schemas.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: core
- evidence: test
- critical: yes
- note: The test includes a live change to a field outside the public schema, such as a transcript path, and checks that no frame carries its name or value.

## Actions

A component acts only through named actions, and a view description can never fire one by itself.

spec[ui.action.gesture]
An action bound in a view description MUST run only from a person's gesture on a drawn component.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: mac, ios, tui, browser
- evidence: test
- critical: yes

spec[ui.action.confirm-spend]
An action bound in a view description that spends fuel or starts work MUST show a confirmation drawn by the app before it runs.
- status: proposed
- source: decisions/0505-named-queries-and-data-classes.md
- applies: mac, ios, tui
- evidence: test
- critical: yes

## Plugins

Plugin interface reaches the app as data, and the daemon composes it into regions.

spec[plugin.view.first-format]
A plugin interface written in the node format of released plugins MUST keep drawing, by conversion to a view description.
- status: proposed
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: plugins, core, mac, ios, tui
- evidence: test

spec[plugin.region.compose-data]
The daemon MUST compose each region from the data that plugins contribute to it.
- status: proposed
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: plugins, core
- evidence: test
- note: `plugin.isolation.out-of-process` keeps plugin code out of the daemon's process, and `plugin.ui.data-only` makes every contribution data.

spec[ui.region.session-row]
Session row regions (`leading_visual`, `badges`, `trailing_actions`, and `context_menu`) MAY accept declarative view-description facet and action bindings composed from data.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0504-fixed-shell-and-composed-regions.md
- applies: core, ui, plugins, mac, ios, tui
- evidence: test

## Record displays

Vapor supplies its own record displays. A package that presents records can use only the parameters the host supplies.

spec[view.inspector.every-kind]
Every record kind MUST have a view Vapor generates from its declared shape, showing its fields, references both ways, recent events, description, and allowed actions.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/1804-views-are-queries-and-layouts.md
- applies: core, ui
- evidence: test

spec[view.contributed.per-kind]
A definition or a data package MUST be able to contribute further views for any record kind, and a person MUST be able to choose among them on each record.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/1804-views-are-queries-and-layouts.md
- applies: core, ui
- evidence: test

spec[view.param.host-bound]
A view's parameters MUST be bound only by the host, from the mission, session, or record it is drawn for.
- status: proposed
- source: decisions/1804-views-are-queries-and-layouts.md
- applies: core, ui
- evidence: test
- critical: yes

spec[view.terminal.fallback]
When the terminal interface cannot draw a view's layout, it MUST show the same rows as a table or the inspector and say so.
- status: proposed
- source: decisions/1804-views-are-queries-and-layouts.md
- applies: tui
- evidence: test

## Controls and appearance

spec[ui.design.site-and-app]
The public site and app surfaces MUST use the same shared tokens for appearance, typography, status, project colours and provider marks.
- status: accepted
- source: owner 2026-12-10
- applies: ui, web, mac, ios, tui, browser
- evidence: test

spec[ui.appearance.system]
An app MUST follow system appearance on first use and let the person choose an appearance in Settings.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui
- evidence: test, journey

spec[ui.status.colours]
Status colours MUST use blue for neutral, green for success, yellow for warning and red for error.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, web
- evidence: test

spec[ui.provider.marks]
Where a surface identifies a provider by its mark, it MUST use the shared provider icon and colour for Claude (orange), Codex (blue) or Antigravity (blue-violet).
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, web
- evidence: test

spec[ui.button.icon]
An icon button MUST use a recognizable action icon, a generous hit target and a short action tooltip shown on hover or, on touch screens, on long press.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, web, browser
- evidence: test, journey

spec[ui.button.group-label]
Buttons MUST pair an icon with a text label only when the icon helps a person tell nearby buttons apart. Back uses a leading chevron beside its label.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, web, browser
- evidence: test, journey

spec[ui.type.weight]
Dense lists MUST use regular weight by default. They SHOULD reserve heavier type for emphasis and may use lighter type for large text.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, web
- evidence: test

spec[ui.chip.project-label]
A project chip MUST show the project name in small regular-weight lowercase type. When a multiword name needs shortening, its label MUST elide the middle and preserve enough of the name to distinguish nearby projects when space allows.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, web
- evidence: test

spec[ui.chip.palette-roles]
The project palette MUST start with a colour distinct from status and provider colours, such as purple, and prioritise distinct colours as further projects appear.
- status: accepted
- source: owner 2026-12-10
- applies: ui, mac, ios, tui, web
- evidence: test

## Retired personal layout updates

spec[ui.copy.replay-independent]
When a shipped view changes, Vapor SHOULD preserve compatible personal edits to components whose identity and binding still agree.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0510-personal-view-updates-and-selection-sources.md
- applies: core, ui
- evidence: test

spec[ui.copy.conflict-keeps-revision]
If a personal edit conflicts with a shipped change, Vapor MUST keep the last working personal layout until the person resolves the conflict. Its data and actions remain subject to current grants.
- status: retired
- replaced-by: ui.layout.built-in
- source: decisions/0510-personal-view-updates-and-selection-sources.md
- applies: core, ui
- evidence: test, journey

## Saved selections

spec[ui.selection.exact-source+2]
Opening a saved selection MUST resolve `(view_id, structural_view_rev)` and each target's canonical Field reference and string `record_rev` under the viewer's current access. Session targets MUST use `trail/<id>`, refusing portable Field citations until `trail/<id>` is known, and a hidden source MUST match an unknown source for agents and plugins.
- status: proposed
- source: decisions/0510-personal-view-updates-and-selection-sources.md
- applies: core, ui
- evidence: test, journey
- critical: yes

spec[ui.selection.semantic-targets+2]
A selection receipt digest MUST bind `(view_id, structural_view_rev)` and each target's canonical Field reference, string `record_rev`, `element_id`, `bound_field_path`, and optional quote. The digest MUST exclude sibling table rows, row order, viewport bounds, and mutable column labels so selections survive layout changes.
- status: proposed
- source: decisions/0510-personal-view-updates-and-selection-sources.md
- applies: ui, mac, ios, tui, web
- evidence: test, journey

## Historical examples

The Vapor UI 0.1.4 example kept each personal layout with its publisher. A conflicting edit preserved the previous revision. Its tests covered simultaneous updates and recovery after an interrupted write. [Fork and recovery tests](https://github.com/vaportown/vapor-ui/blob/2918fe77236981645c834f81410a71a3d31d0648/Tests/panel-store.test.mjs)

The Forum examples displayed read-only cards from a `vapor-view-v1` block. The Mac, iPhone, and terminal tests switched between the cards and their source. Unsupported content stayed readable as text. [Supported nodes](https://github.com/vaportown/vapor-mac/blob/00d7eb36fc30658aec500b10abc5b392c26991d3/Sources/VaporMacCore/ForumInlinePanel.swift) · [Mac window](https://github.com/vaportown/vapor-mac/blob/00d7eb36fc30658aec500b10abc5b392c26991d3/Tests/VaporAppTests/ForumPanelInteractionTests.swift) · [iPhone](https://github.com/vaportown/vapor-mac/blob/00d7eb36fc30658aec500b10abc5b392c26991d3/ios/UITests/ForumInlinePanelTests.swift) · [Terminal](https://github.com/vaportown/vapor/blob/fd189b96092e15eec403ddcae76c188988e758a5/crates/vapor-tui/tests/session_journey.rs)

The Mac table editor previewed changes from chat or Forum. A separate feature in Vapor 0.7.18 stored a comment and a byte range against a post revision. It required the local person’s permission. [Mac review](https://github.com/vaportown/vapor-mac/blob/00d7eb36fc30658aec500b10abc5b392c26991d3/Sources/VaporApp/MainWindow/SessionTableProposalReview.swift) · [Field storage](https://github.com/vaportown/vapor/blob/fd189b96092e15eec403ddcae76c188988e758a5/crates/vapor-store/src/forum_quotes.rs) · [Local person check](https://github.com/vaportown/vapor/blob/fd189b96092e15eec403ddcae76c188988e758a5/crates/vapord/src/http.rs#L78-L93)

The examples above predate decision 0513. The [selection rules](../decisions/0510-personal-view-updates-and-selection-sources.md) require a fresh access check when opening a saved source.

## Action hierarchy and recovery

spec[ui.action.primary]
Each decision region MUST emphasize at most one next action. The effect, destination, and consequences of a commitment MUST be available before it is taken.
- status: proposed
- source: decisions/0511-action-names-and-emphasis.md
- applies: ui, mac, ios, tui, web, browser
- evidence: test, journey

spec[ui.button.effect]
A control MUST use a visible action name for an ambiguous, destructive, or permission-changing effect. An icon alone MAY represent a familiar low-risk action with an accessible name and a discoverable hint.
- status: proposed
- source: decisions/0511-action-names-and-emphasis.md
- applies: ui, mac, ios, tui, browser, web
- evidence: test, journey

spec[ui.action.check-before-repeat]
Checking a previous launch MUST NOT send another prompt. Repeating a send MUST be a distinct action bound to the destination the person chose.
- status: proposed
- source: decisions/0511-action-names-and-emphasis.md
- applies: core, mac, ios, tui, ui
- evidence: test, journey

spec[ui.empty.next-action]
A surface MUST distinguish first use, no matches, missing access, and a lost connection, and offer a next action available in that state.
- status: proposed
- source: decisions/0511-action-names-and-emphasis.md
- applies: ui, mac, ios, tui, web, browser
- evidence: test, journey

spec[ui.journey.evidence]
A replay MUST identify the action and observable result of each step and report missing checks. Reusing a shared render MUST preserve each journey's checks.
- status: proposed
- source: decisions/0511-action-names-and-emphasis.md
- applies: ui, mac, ios, tui, web, browser
- evidence: test, journey
