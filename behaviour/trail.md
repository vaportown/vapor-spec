# Trails

A trail is the one record of a session across every harness it runs on, and it carries the session's fuel and routing decisions. These statements fix what other components can rely on: trail ids, the trail event model, fuel figures, what Vapor keeps of session content, how a switch hands context over, and the lifecycle events that triggers bind to.

## One trail per session

A session keeps one trail from start to end. Each stretch on one harness and one native session is a segment, and each agent that a client starts inside the session is a lane of the same trail.

spec[trail.identity.one-per-session]
Each session MUST have exactly one trail, and each trail MUST record exactly one session.
- status: accepted
- source: owner 2026-12-07
- applies: trail, core
- evidence: test

spec[trail.identity.stable]
A trail id MUST NOT change when the session switches harness, when the trail is exported and imported on another host, or when its trail events are decoded again.
- status: proposed
- source: decisions/0100-trail-id-from-the-session-id-at-start.md
- applies: trail
- evidence: test

spec[trail.identity.derived]
A trail id MUST be derived from the host id and the session id held when the session started, and MUST be stored with the session's record and never recomputed.
- status: proposed
- source: decisions/0100-trail-id-from-the-session-id-at-start.md
- applies: trail, core
- evidence: test

spec[trail.identity.any-session-id]
Wherever Vapor accepts a trail id, it MUST also accept any id of the same session and resolve it to that session's trail.
- status: proposed
- source: decisions/0100-trail-id-from-the-session-id-at-start.md
- applies: trail, core
- evidence: test

spec[trail.segment.per-stretch]
A trail MUST hold one segment for each stretch of the session on one harness and one native session.
- status: proposed
- source: decisions/0003-trail-is-the-session-record.md
- applies: trail, core
- evidence: test

spec[trail.switch.recorded]
The trail MUST record every switch of its session, with its cause, the harness and model before and after, and whether context was carried by the trail, by a forked native session, or not at all.
- status: proposed
- source: decisions/0003-trail-is-the-session-record.md
- applies: trail, core
- evidence: test

spec[trail.lane.child]
An agent that a client starts inside a session MUST be recorded as a lane of that session's trail, linked to the trail event that started it.
- status: proposed
- source: decisions/0003-trail-is-the-session-record.md
- applies: trail
- evidence: test

spec[trail.lane.started-session]
A session that another session or a mission starts MUST have its own trail, and that trail MUST name the trail and trail event, or the mission, that started it.
- status: proposed
- source: decisions/0003-trail-is-the-session-record.md
- applies: trail, core
- evidence: test

## Trail events and adapters

Adapters are the only code that reads a client's own session files. Vapor keeps an index and decodes the rest on each read, so trail event ids come from the native records and stay the same on every decode.

spec[trail.event.id-stable]
A trail event decoded from a native record MUST get the same id every time that record is decoded, on any host.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail
- evidence: test

spec[trail.event.unknown-forwarded]
A component that stores or forwards trail events MUST keep trail event kinds, fields, and values it does not know.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail, core, tui, mac, ios, trail-ui
- evidence: test

spec[trail.event.extension-namespace]
Vapor MUST accept a trail event kind outside the core set only under the namespace of the component or plugin that appends it.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail, core, plugins
- evidence: test

spec[trail.event.append-once]
Appending a trail event that Vapor writes MUST be idempotent: a repeated append with the same key MUST leave the trail unchanged.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail, core
- evidence: test

spec[trail.event.vapor-text]
Vapor context MUST be recorded as context from Vapor and MUST NOT count as a prompt from a person, and the person's own text in the same prompt MUST still count as theirs.
- status: proposed
- source: decisions/0105-primer-in-the-first-prompt.md
- applies: trail, core
- evidence: test

spec[trail.adapter.only-reader]
A component that is neither an adapter nor the current fuel meter MUST NOT read a client's native session format.
- status: proposed
- source: decisions/0109-vapor-trail-stays-one-settling-meter.md
- applies: trail, core, tui, mac, ios, trail-ui
- evidence: test

spec[trail.meter.in-process]
The daemon MUST price live and settled session usage in-process through the shared zero-I/O trail library crate rather than spawning a subprocess per event or tick, while keeping the standalone trail CLI on the same crate and price basis for export and inspection.
- status: proposed
- source: decisions/0109-vapor-trail-stays-one-settling-meter.md
- applies: trail, core
- evidence: test, budget
- critical: yes

## Fuel

Fuel is computed from stored usage counts and a named price basis. The daemon reads the client's own files as a session runs, so a running session has a fuel figure that no caller can supply.

spec[trail.fuel.recorded]
A trail MUST record the usage of its session, and Vapor MUST be able to state the session's fuel from the trail alone.
- status: accepted
- source: owner 2026-12-07
- applies: trail
- evidence: test

spec[fuel.session.every]
Vapor MUST measure fuel for every session, whether or not the session belongs to a mission or has a fuel budget.
- status: accepted
- source: owner 2026-12-07
- applies: trail, core
- evidence: test, journey
- note: Every launch Vapor builds is metered because it comes from one launch plan: `routing.launch.plan`.
- note: A session's fuel excludes helper overhead (`helper.overhead`).

spec[fuel.cli.shown]
The CLI MUST print the fuel of a session.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey
- was: fuel.surface.cli

spec[fuel.cli.agents]
An agent MUST be able to read the fuel of sessions through the CLI.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test
- note: Owner: fuel is exposed in the CLI "so that eg agents can use it for routing decisions or self-improvement through transcript analysis."

spec[fuel.unit.cent]
One fuel MUST equal one US cent of usage at the standard API list price of the model that did the work.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail, core
- evidence: test
- note: This is the unit Vapor Trail already publishes, stored as integer microfuel. The owner defines fuel as a normalized cost and has not ruled on the unit.

spec[fuel.usage.once]
A model call MUST be counted once, even when the native session reports it more than once or in more than one file.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail
- evidence: test
- critical: yes

spec[fuel.price.basis]
Every fuel figure, shown or stored, MUST name the price basis it was computed with.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail, core, tui, mac, ios
- evidence: test

spec[fuel.price.unpriced]
When a model call cannot be priced, the fuel figure MUST count it as unpriced with a reason and MUST NOT estimate its price.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail
- evidence: test

spec[fuel.session.running]
While a session runs, the daemon MUST compute a fuel figure for it from the client's own records alone, including every model call recorded so far and the time of the newest one, and MUST NOT accept a fuel reading from any caller.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail, core
- evidence: test, journey, budget
- critical: yes

spec[fuel.session.lanes]
A session's fuel MUST include the fuel of every lane of its trail.
- status: proposed
- source: decisions/0003-trail-is-the-session-record.md
- applies: trail
- evidence: test

spec[fuel.session.breakdown]
Vapor MUST report a session's fuel by turn, by lane, by segment, and by model.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail, core
- evidence: test

spec[fuel.cli.machine-readable]
The CLI MUST offer every fuel figure it prints in a form a program can read.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: core
- evidence: test
- was: fuel.surface.machine-readable

spec[trail.fuel.estimate-data]
A trail MUST keep the data needed to estimate a session's fuel later, joined to the routing decision that chose the session's harness and model.
- status: accepted
- source: owner 2026-12-07
- applies: trail, core
- evidence: test
- note: Owner: "perhaps we can eventually automatically estimate fuel cost using trails as a dataset ... make sure the foundations are strong (eg data in trail, seam with routing)." Decisions 0106 and 0403 hold the fields.

spec[trail.settle.final]
When a session has ended and every lane is complete, the trail MUST settle with a final fuel figure, or MUST state the reason it cannot.
- status: proposed
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- applies: trail, core
- evidence: test

## Routing decisions

The router's decisions live in the trail of the session they routed, so they can later be joined with the fuel and outcome that followed.

spec[routing.decision.in-trail]
Vapor MUST store each routing decision in the trail of the session it routed.
- status: accepted
- source: owner 2026-12-07
- applies: trail, core
- evidence: test

spec[routing.decision.observed]
When a client reports the model and effort that served a routed session, the trail MUST store them beside the routing decision they answer.
- status: proposed
- source: decisions/0106-routing-decisions-in-the-trail.md
- applies: trail, core
- evidence: test

## Session content and privacy

By default Vapor keeps no copy of what a person or an agent wrote in a session. It does keep derived text by default: summaries, titles, extracted items, and error signatures that it makes from a session (decision 0911). It reads that content from the client's own files when someone opens the session, and keeps a copy only when the person turns retention on. The rule for content that leaves the host through the relay is `session.content.relay-opt-in`.

The owner calls the trail "the portable harness agnostic session data". Keeping content by reference means a trail loses its content when the client's files are gone and nothing was retained. That narrows portability, and the default waits on the owner.

spec[trail.content.default+2]
By default Vapor MUST NOT copy the text of prompts, answers, reasoning, tool inputs, or tool outputs into its own store, apart from the derived text of `digest.stored-apart` and the addresses and project-relative paths of `trail.link.addresses-setting`.
- status: proposed
- source: decisions/0911-digests-stored-by-default.md
- applies: trail, core
- evidence: test
- critical: yes
- note: A narrowing of the trail as portable session data. The owner decides the default.

spec[trail.content.retain-opt-in]
Vapor MUST retain session content only after the person turns retention on for the host or for one trail.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, core
- evidence: test
- critical: yes

spec[trail.content.no-sync]
Retained content MUST NOT enter sync.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, core
- evidence: test
- critical: yes

spec[trail.content.expired]
When the client's files are gone and no content was retained, the trail MUST still report its turns, tool names, usage, fuel, and routing decisions, and MUST say that the content is gone.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, tui, mac, ios
- evidence: test

spec[trail.content.forget]
The person MUST be able to delete retained content for one trail or for all trails, and the deletion MUST leave usage, fuel, and routing decisions intact.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, core
- evidence: test

spec[trail.content.excluded]
A native session that the person's exclusion rules match MUST NOT be shown, exported, or retained.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.content.paths-private]
The location of a client's files MUST NOT appear in a response sent off the host, in an export, or in a lifecycle event.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, core, web
- evidence: test
- critical: yes

spec[trail.content.redact-leaving]
Content that leaves the host through the relay, in an export, or in a recap for another provider MUST have secrets redacted unless the person asks for the raw form.
- status: proposed
- source: decisions/0102-session-content-stays-by-reference.md
- applies: trail, core
- evidence: test

## Reading trails

Surfaces and agents read trails through the daemon. These statements keep readers correct across adapter upgrades and keep every documented Vapor Trail command working through the CLI.

spec[trail.read.cursor-reset]
When trail events are decoded again under a new adapter revision, a cursor issued before MUST be refused with a reset and MUST NOT be answered from another position.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail, core
- evidence: test

spec[trail.read.live]
A reader MUST be able to subscribe to a lane of a running session and receive each new trail event without polling.
- status: proposed
- source: decisions/0101-trail-is-an-index-plus-decode.md
- applies: trail, core
- evidence: test, journey

spec[trail.read.old-daemon]
When the CLI meets a daemon without trail routes, every trail command that worked with that daemon before MUST still work.
- status: proposed
- source: decisions/0109-vapor-trail-stays-one-settling-meter.md
- applies: core
- evidence: test

spec[trail.cli.staged-forms+2]
Every command form that Vapor Trail's documents describe MUST keep its meaning when the CLI passes it to Vapor Trail.
- status: proposed
- source: decisions/0109-vapor-trail-stays-one-settling-meter.md
- applies: core, trail
- evidence: test

## Switching and the primer

A switch to another harness can hand over the trail id and a recap. Every session Vapor starts gets the primer, which says where to read more.

spec[session.switch.carries-trail]
A session's trail id MUST be usable to carry the session's context to another harness when the session switches.
- status: accepted
- source: owner 2026-12-07
- applies: core, trail
- evidence: test, journey
- note: Owner: "the trail can also be used as a compact way to transmit context between harnesses when switching, like passing the trail id". `trail.switch.recorded` records whether context was carried by the trail, by a forked native session, or not at all.

spec[trail.recap.by-id]
A harness that holds a trail id MUST be able to get the recap of that trail through the CLI.
- status: proposed
- source: decisions/0104-recap-and-trail-id-on-switch.md
- applies: core, trail
- evidence: test, journey

spec[session.switch.context-file-deleted]
Vapor MUST delete the file it writes to carry context for a switch once the new harness ends its first turn, and no later than one day after the switch.
- status: proposed
- source: decisions/0104-recap-and-trail-id-on-switch.md
- applies: core
- evidence: test

spec[session.primer.given]
Vapor MUST give each session it starts enough context about Vapor's concepts, including the session's trail, for the agent to use them.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, journey

spec[session.primer.environment]
Every session that Vapor starts MUST have its trail id in its environment.
- status: proposed
- source: decisions/0105-primer-in-the-first-prompt.md
- applies: core
- evidence: test

## Lifecycle events

The trail store reports a small set of facts to the daemon's event log, so a trigger can bind to a trail opening, a turn ending, or a trail settling, which the event log names `trail.closed`. Session content never enters the log.

spec[trail.lifecycle.catalogue]
Vapor MUST emit a trail lifecycle event when a trail opens, when a native session joins it, when a turn of the session starts or ends, and when the trail settles.
- status: proposed
- source: decisions/0107-lifecycle-events-in-the-registry.md
- applies: trail, core
- evidence: test
- note: The owner's statement that triggers can bind to these events is `trigger.lifecycle.built-in`.

spec[trail.lifecycle.no-content]
A trail lifecycle event MUST carry ids and numbers only, and MUST NOT carry session content.
- status: proposed
- source: decisions/0107-lifecycle-events-in-the-registry.md
- applies: trail, core
- evidence: test
- critical: yes

## Session facts

Facts are what Vapor takes from a trail without a model: links, forge references, projects, models, effort, fuel, and aggregates. They hold no sentence of the session, and they can always be computed again from the trail. Projects, models, prices, and aggregates are in `session-facts.md`.

spec[trail.facts.no-model]
Vapor MUST compute links, forge references, projects, model identity, effort, fuel, and session aggregates without asking a model.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[trail.facts.from-trail]
Every session fact MUST be computable again from the session's trail alone, including the trail events Vapor wrote.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.facts.recompute]
When an adapter or the fact extractor changes how a session's facts are derived, Vapor MUST compute those facts again for every trail whose source can still be read, and MUST mark the facts of the others as computed by the earlier revision.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: trail
- evidence: test

spec[trail.facts.no-context-text]
Vapor's stored facts MUST NOT hold text from a session's prompts, answers, reasoning, tool inputs, or tool outputs, other than addresses.
- status: proposed
- source: decisions/1001-addresses-are-metadata.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.facts.relative-paths]
Facts MUST name a file by its path relative to its project's root, and MUST NOT carry an absolute path.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.facts.error-signature-derived]
An error signature MUST be stored as derived text, apart from facts, and MUST be deleted and no longer computed while derived text is turned off.
- status: proposed
- source: decisions/1014-error-signature-is-derived-text.md
- applies: trail, core
- evidence: test
- critical: yes

spec[trail.facts.changed-event]
When a session's stored facts change, Vapor MUST emit one event that names the session and the changed turns, with ids and counts only.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: core
- evidence: test

spec[trail.facts.same-on-every-host]
The same trail MUST yield the same facts on every host that holds the same trail events and the same catalog data.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: trail
- evidence: test

## Links

spec[trail.link.per-turn]
For each turn, Vapor MUST collect the links that appear in its tool calls, its reasoning, and its responses.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[trail.link.audit]
Vapor MUST record whether a tool call read, wrote, or created the object a link names.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[trail.link.context]
Each link MUST be recorded with where it was seen (turn, trail event, and role) and with typed context about its use.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test

spec[trail.link.context-by-pointer]
The text around a link MUST be kept only as a position and a hash, and read from the session's content when asked for.
- status: proposed
- source: decisions/1001-addresses-are-metadata.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.link.id-stable]
A link MUST have the same id on every host and in every session, computed from its normalized address or recognized key alone.
- status: proposed
- source: decisions/1002-recognizers-as-data.md
- applies: trail
- evidence: test

spec[trail.link.normalized]
Vapor MUST store one normalized address per link and session, without user information, and without a query or fragment unless a recognizer names it as identifying.
- status: proposed
- source: decisions/1001-addresses-are-metadata.md
- applies: trail
- evidence: test

spec[trail.link.secrets-dropped]
Vapor MUST NOT store an address whose query or shape is known to carry a secret.
- status: proposed
- source: decisions/1001-addresses-are-metadata.md
- applies: trail
- evidence: test
- critical: yes

spec[trail.link.bounded]
Vapor MUST bound the links and sightings it stores per session, and MUST keep exact counts beyond the bound.
- status: proposed
- source: decisions/1000-facts-are-a-trail-projection.md
- applies: trail
- evidence: test, budget

spec[trail.link.addresses-setting]
The person MUST be able to choose whether Vapor stores link addresses, only forge references and project paths, or counts alone.
- status: proposed
- source: decisions/1001-addresses-are-metadata.md
- applies: trail, core
- evidence: test

spec[trail.link.recognizers-data]
Recognizers that turn an address into a typed reference MUST be data, so that a new forge, host, or kind needs no code change.
- status: proposed
- source: decisions/1002-recognizers-as-data.md
- applies: trail
- evidence: test

spec[trail.link.person-recognizers]
The person MUST be able to add recognizers, and a plugin MUST be able to declare recognizers in its own namespace.
- status: proposed
- source: decisions/1002-recognizers-as-data.md
- applies: trail, plugins
- evidence: test

## Forge references

spec[trail.forge.alternatives]
Vapor MUST recognize pull requests, issues, commits, branches, repositories, reviews, and CI runs on GitHub and on the popular forges that serve as alternatives to it.
- status: accepted
- source: owner 2026-12-08
- applies: trail
- evidence: test
- note: The forges are listed in decision 1002.

spec[trail.forge.canonical]
Every address and text form that names the same forge object MUST map to one canonical reference string.
- status: proposed
- source: decisions/1002-recognizers-as-data.md
- applies: trail, forum
- evidence: test

spec[trail.forge.self-hosted-offline]
Vapor MUST recognize a self-hosted forge from local configuration and the address itself, without a network call.
- status: proposed
- source: decisions/1002-recognizers-as-data.md
- applies: trail
- evidence: test

spec[trail.forge.ask-only-when-enabled]
Vapor MUST NOT send a request to a forge unless the person turned forge requests on for that host.
- status: proposed
- source: decisions/1003-forge-requests-opt-in.md
- applies: trail, core
- evidence: test
- critical: yes

spec[trail.forge.person-signin]
A forge request MUST use the forge's own command-line sign-in, and Vapor MUST NOT read, copy, or store a forge credential.
- status: proposed
- source: decisions/1003-forge-requests-opt-in.md
- applies: core
- evidence: test
- critical: yes

spec[trail.forge.degrade]
With no network or no forge sign-in, Vapor MUST derive facts from local signals and MUST say which forge facts are pending or unavailable.
- status: proposed
- source: decisions/1003-forge-requests-opt-in.md
- applies: trail, core
- evidence: test
