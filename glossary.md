# Glossary

Each concept in the Vapor projects has one name, and this file is where that name is set. Code, interfaces, documents, and agents use these names. When the owner renames a concept, the entry records the old name under `was:` and the name check counts every remaining use in every repository until none is left.

[`FORMAT.md`](FORMAT.md) defines the entry syntax. A `ruled` term was named by the owner. A `proposed` term was named by an agent and waits for the owner.

## People and programs

term[person]
The human who uses Vapor on their hosts. A Field, its missions, triggers, and retained content belong to a person.
- status: proposed
- since: 2026-12-07
- source: decisions/0004-words-for-people-hosts-and-the-relay.md
- never: user
- note: "The owner" in this repository means the person who rules on the spec, as in `source: owner`. A record's owner is written "the person" or "the person it belongs to".

term[host]
One machine that runs a Vapor daemon, with its own host id. Missions, events, and session ids are unique only on their host.
- status: proposed
- since: 2026-12-07
- source: decisions/0004-words-for-people-hosts-and-the-relay.md
- note: "Machine" stays usable in prose, as in the owner's "on my machine". "Device" means a phone, tablet, or computer that a person signs in on, which may not run a daemon.

term[presence]
What a host can tell about whether its person is free to be interrupted. It is one coarse state: away, idle, typing, watching, on a call, sharing, available, or unknown.
- status: proposed
- since: 2026-12-18
- source: decisions/2800-person-presence-on-the-host.md
- note: Presence describes the person. It never names the application, window, or process behind a state.

term[attention]
The turn to interrupt the person at one host, which one program holds at a time. A program asks for it, waits in line, and releases it when it has shown what it needed.
- status: ruled
- since: 2026-12-19
- source: owner 2026-12-19
- note: Attention is the turn to interrupt, not the state of something that needs the person. A session that cannot continue without the person needs you.
- note: The owner kept both words on 2026-12-19. "Needs you" names what waits on the person. "Attention" names the turn a program takes to show it. Use each only in its own sense.

term[provider]
A supported AI subscription product whose harnesses Vapor can run: Claude, Codex, or Antigravity. Harnesses are grouped by provider.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: vendor, backend
- note: Owner: "Harnesses ... should be grouped by supported Providers (Claude, Codex, Antigravity)".
- note: Vapor Trail has used "provider" for the model maker and "harness" for the provider. Both uses move to this glossary's words.

term[harness]
One AI subscription profile set up on a host. Two Codex logins on one host are two Codex harnesses, and they are not exactly interchangeable.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- was: account
- kept: "Account" stays correct for the vapor.town account and for accounts outside Vapor, such as a GitHub, Stripe, or Apple account. The sign-in at a provider is a "provider login".
- never: seat, subscription
- ignore: (?i)vapor\.town account
- ignore: (?i)(?<![-\w])(?:billing|cloud|user|github|stripe|apple|google|openai|anthropic) accounts?\b
- ignore: \baccount/(?:read|rateLimits|rateLimitResetCredit|login|logout|updated)\b
- note: Owner: "AI subscription profiles are 'harnesses'. if i have 2 codex accounts, they are both codex harnesses ... each account controls a different harness, and they aren't exactly fungible."
- note: The word is a noun. The writing rules ban it as a verb. "Test harness", "proof harness", and "Kani harness" keep their usual meaning.
- note: The name leaves room for harnesses built on other clients, such as OpenCode, OpenClaw, and Hermes.
- note: "Profile" is not refused: the owner defines a harness as a profile and asks for "some notion of profiles" for harnesses on other clients.
- note: Decision 0002 records a harness as a client, its configuration folder, and the provider login it is signed in to. That breakdown is a proposal, not the owner's words.

term[provider login]
One sign-in at a provider. It owns the plan, the usage meters, and whether usage is included in the plan. Every harness is signed in to one provider login, and several harnesses can share one.
- status: proposed
- since: 2026-12-07
- source: decisions/0002-harness-provider-client-vendor.md
- never: payer
- note: Today's code calls it the payer, and Vapor Trail keys it as an opaque "account" key.
- note: Ruling 15: "provider account" is not used. The name check counts it in product repositories.
- note: The owner wrote that "each account controls a different harness". Letting several harnesses share one provider login departs from that and waits on the owner.

term[client]
The agent program a harness runs: Claude Code, the Codex CLI, or the Antigravity CLI. Today each provider has one client. A later harness may pair a provider's subscription with another client.
- status: proposed
- since: 2026-12-07
- source: decisions/0002-harness-provider-client-vendor.md
- never: agent CLI, vendor CLI

term[vendor]
The company whose models a provider serves: Anthropic, OpenAI, or Google.
- status: proposed
- since: 2026-12-07
- source: decisions/0002-harness-provider-client-vendor.md
- never: model maker, lab

term[pool]
All harnesses set up on a host. Routing chooses from the pool.
- status: proposed
- since: 2026-12-07
- source: decisions/0002-harness-provider-client-vendor.md

term[offer]
One model that one harness can run, with its vendor, its efforts, its context size, and whether it bills beyond the plan. An offer is eligible when it passes every check of the router's filter at that moment.
- status: proposed
- since: 2026-12-07
- source: decisions/0002-harness-provider-client-vendor.md
- never: route option, model slot

term[client program]
A person's own program that drives Vapor on the same computer through the typed client library or the MCP surface, under one grant the person gave it.
- status: proposed
- since: 2026-12-10
- source: decisions/1707-client-programs-act-under-their-own-grant.md
- note: A client alone is the agent program a harness runs. A client program is never that.

term[connection]
A credential the person stores on one computer, with the hosts it may be sent to and how it authenticates, written by the person and never shown again.
- status: proposed
- since: 2026-12-10
- source: decisions/2000-connections-keep-credentials-from-sessions.md

term[brokered request]
An HTTP request that Vapor builds and sends with a connection on a session's behalf, returning only the response to the session.
- status: proposed
- since: 2026-12-10
- source: decisions/2000-connections-keep-credentials-from-sessions.md

## Sessions and trails

term[session]
One conversation with a harness. A session can switch to another harness and stays the same session: Vapor switches it at a usage limit by the routing rules, and a person can switch it by hand to change model or harness.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- was: task
- kept: "Task" stays correct for a unit of work a person or agent takes on in Vapor Forum, and for the language features named Task.
- never: conversation, chat, thread
- ignore: \bTask(?=\s*[{<(.@])
- ignore: \bTask(?:Group|Local|Priority|Handle)\b|\bwith(?:Throwing)?TaskGroup\b|\bwithTaskCancellationHandler\b|\baddTask\b|\bBG\w*Task\w*|\bdataTask\b
- ignore: \b[a-z]\w*Task(?=\s*[?!]?\s*(?:\.cancel\(|\.value\b|==?\s*nil\b|=\s*Task\b|:\s*Task\b))
- ignore: \btask(?=\s*:\s*Task\b)
- ignore: ^\s*\.task\s*[{(]
- ignore: \btokio::task\b|\btask::(?:spawn\w*|yield_now|JoinHandle|block_in_place|JoinSet|LocalSet)\b
- ignore: (?i)\bforum[ _]+(?:active[ _])?tasks?\b|forum_+(?:active_)?tasks?\w*|\bForumTasks?\w*|\btask[ _-]claims?\b
- ignore: \btask[-_](?:notification|complete)\b
- ignore: (?i)\btask[- ]list[- ]items?\b|\bmd-task\w*
- note: Owner: "a conversation with a harness is called a 'session'. these sessions can switch between harnesses."
- note: Other things called a session take a qualifier: a native session, a Rex session, a sign-in session.

term[native session]
The conversation record a client keeps for itself, with the client's own id. One session holds one native session per stretch on a harness.
- status: proposed
- since: 2026-12-07
- source: decisions/0003-trail-is-the-session-record.md
- never: provider session, client session

term[switch]
A session's move to another harness or model. Vapor switches a session at a usage limit, and a person or an agent can switch one by hand.
- status: proposed
- since: 2026-12-07
- source: decisions/0408-manual-switch-in-the-rotation-machine.md
- never: swap
- note: Owner: "these sessions can switch between harnesses."
- note: "Rotation" stays in use for the switch that Vapor starts at a usage limit.

term[trail]
The portable record of a session, independent of any harness. A trail has an id, keeps the session's events in order across every harness the session ran on, and carries its fuel and its routing decisions. Passing a trail id is a compact way to hand context to another harness.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: transcript, history, log
- note: Owner: "the portable harness agnostic session data is called a 'trail'."
- note: Vapor Trail is the component that records and reads trails. A transcript is a client's own file, which a trail is built from.

term[turn]
One prompt to a session, or to one lane of its trail, and everything the agent does until it stops and hands back. A session's turns are the turns of its main lane, numbered across every segment.
- status: proposed
- since: 2026-12-07
- source: decisions/0003-trail-is-the-session-record.md
- never: exchange, round
- note: Owner: "if a turn crosses the fuel budget, it will stop." The owner used the word and has not ruled on it.
- note: One entry shared by trails, missions, and session rendering. Vapor Trail has called this an exchange.

term[chapter]
A sequence of turns in one session that share an objective. Its summary describes the work through its latest finished turn.
- status: proposed
- since: 2026-12-10
- source: decisions/0913-turns-form-chapters.md

term[segment]
One stretch of a session on one harness and one native session. A trail holds one segment per stretch, and a switch ends one segment and starts the next.
- status: proposed
- since: 2026-12-07
- source: decisions/0003-trail-is-the-session-record.md
- never: leg, hop, span

term[lane]
One line of work inside a trail: the main conversation, or one agent that a client started inside the session. Each lane other than the main one has its own child native session.
- status: proposed
- since: 2026-12-07
- source: decisions/0003-trail-is-the-session-record.md
- never: sidechain, branch
- note: In ultra mode, each agent the lead directs is a lane of its session's trail.

term[piece]
One unit of content inside a trail event: text, an image, a file, a diff, or raw data, fetched on its own by reference when it is large.
- status: proposed
- since: 2026-12-07
- source: decisions/0101-trail-is-an-index-plus-decode.md
- never: chunk, blob
- note: Ruling 19 gives "piece" to stored content and "part" to missions.

term[trail event]
One typed, ordered entry in a trail: decoded from a client's native record by an adapter, or written by Vapor. A trail event decoded from a native record has the same id on every decode.
- status: proposed
- since: 2026-12-07
- source: decisions/0101-trail-is-an-index-plus-decode.md
- never: trail item, trail record
- note: A trail lifecycle event is an entry in the daemon's event log about a trail. A trail event lives in the trail.

term[adapter]
The code that reads one client's native session format and turns it into trail events. It is the only code that knows that format.
- status: proposed
- since: 2026-12-07
- source: decisions/0101-trail-is-an-index-plus-decode.md
- never: parser, importer
- note: Alone, the word means a trail adapter. Per-client code that sets up ultra mode is an "ultra mode adapter".

term[fuel meter]
The component that computes a session's fuel from native records. One fuel meter settles fuel at a time, and a setting names it.
- status: proposed
- since: 2026-12-07
- source: decisions/0109-vapor-trail-stays-one-settling-meter.md
- note: A provider login's quota counters are its "usage meters", a different thing.

term[primer]
The short, fixed text that tells a session Vapor started how to work with Vapor and where to read more. Each client gets it through its own instructions at launch.
- status: proposed
- since: 2026-12-07
- source: decisions/0110-primer-in-each-client-instructions.md
- never: preamble, preload

term[Vapor context]
Text that Vapor gives a session: the primer, the plan note, and a recap. It is never the person's prompt.
- status: proposed
- since: 2026-12-07
- source: decisions/0404-plan-note-in-first-prompt.md
- never: injected context

term[recap]
A compact rendering of a trail, built for an agent to read. A harness that takes over a session by its trail receives the trail id and a recap.
- status: proposed
- since: 2026-12-07
- source: decisions/0104-recap-and-trail-id-on-switch.md
- never: handoff bundle

term[fuel]
The normalized cost of intelligence. Trails record fuel, Vapor shows it in its surfaces and in the CLI so that people and agents can use it, and missions are limited by it.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: credits, cost units, tokens
- note: Owner: "trails encode a concept called 'fuel', which is our notion of a normalized cost for intelligence."
- note: The unit is the proposed `fuel.unit.cent`: one fuel is one US cent at list price, the definition Vapor Trail already publishes. The owner has not ruled on it.

term[price basis]
The named, pinned table of list prices that a fuel figure was computed with.
- status: proposed
- since: 2026-12-07
- source: decisions/0103-fuel-derived-with-a-price-basis.md
- never: rate card, price version

term[pause]
The state of a turn that is open and stopped, or ended early, until something happens: a person answers, a limit resets, or agents it started finish.
- status: proposed
- since: 2026-12-08
- source: decisions/0900-turn-states-from-ranked-signals.md
- never: blocked, stall

term[activity line]
The one line that says what a working session is doing now: its newest thinking or response, and a summary of its tool calls.
- status: proposed
- since: 2026-12-08
- source: decisions/0901-activity-line-by-rule.md
- never: status line

term[digest]
What Vapor derives from a finished turn with a model: a short summary, an outcome, a needs-you level, and the items that need the person.
- status: proposed
- since: 2026-12-08
- source: decisions/0903-final-digest-one-call.md
- note: A recap is a deterministic rendering of a trail for another harness. A digest is model output for a person.

term[helper call]
A short, tool-free model call that Vapor makes for its own purposes on a harness in the pool. It is not a session.
- status: proposed
- since: 2026-12-08
- source: decisions/0910-helper-is-not-a-session.md
- never: background session, side session

term[project]
A body of work that sessions do, identified by its repository across every clone, fork, and host, or by its folder when it has no repository.
- status: proposed
- since: 2026-12-08
- source: decisions/1004-project-id-from-remote-joined-by-history.md
- never: workspace, repo group

term[model family]
Every version of one named model line, such as each release of one vendor's mid-tier model. Vapor names a model by its family.
- status: proposed
- since: 2026-12-08
- source: decisions/1007-families-from-vapor-catalog.md
- never: model line, model name

term[forge]
A service that hosts repositories with pull requests, issues, and CI, such as GitHub or a self-hosted GitLab.
- status: proposed
- since: 2026-12-08
- source: decisions/1002-recognizers-as-data.md
- never: code host, git host

term[Health]
Observations of progress, interruptions, resource use, and reliability for sessions, missions, harnesses, installations, and hosts.
- status: proposed
- since: 2026-12-12
- source: decisions/2500-health-from-observed-outcomes.md

term[autonomy]
The share of automatic approval reviews resolved without involving a person, shown with the number of decisions observed.
- status: proposed
- since: 2026-12-12
- source: decisions/2500-health-from-observed-outcomes.md

term[active time]
The time a session spent working: the union of its turns' working intervals, without waits for the person and without the pauses between turns.
- status: proposed
- since: 2026-12-08
- source: decisions/1011-active-time-as-union.md
- never: busy time, wall time

term[error signature]
One normalized line that identifies an error a tool or a client reported in a turn, with paths, numbers, and secrets removed.
- status: proposed
- since: 2026-12-08
- source: decisions/1207-search-content-classes.md

term[facet]
A named value that Vapor or a plugin attaches to a session or another record, under its own namespace, such as the landing of a pull request or session art.
- status: proposed
- since: 2026-12-10
- source: decisions/1612-session-facets-leave-by-an-allow-list.md

term[typed prompt]
Text that Vapor types into a running harness's terminal as if the person typed it, such as a handoff prompt, an inbox message, or the sentence that continues a session.
- status: proposed
- since: 2026-12-10
- source: decisions/1613-typed-prompts-refuse-what-is-not-text.md

## Missions

term[mission]
A unit of work with one or more sessions. It can start from one prompt and continue on its own when you give it a trigger.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-12
- never: job, automation
- note: Every session belongs to one mission. A mission needs a manager only when it wakes on its own. A mission can use a workflow or proceed without one.

term[workflow]
A reusable procedure a mission can follow.
- status: ruled
- since: 2026-12-12
- source: owner 2026-12-12
- note: A revision describes the steps. The mission holds the state of each run.

term[manager]
The session that runs a mission. A trigger wakes it. It decides whether to run, starts the working sessions, and when they finish decides whether to run again and whether cleanup or a notification is needed. It uses a mid-tier model and takes short turns.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: orchestrator, supervisor, coordinator
- note: Owner: "for any mission, there is a manager", "a session using a midtier model".
- note: Since 2026-12-09 the accepted statements govern where this definition differs (decision 1608): only a mission that wakes on its own has a manager (`manager.mission.every`), and a manager decides a mission's next step, such as whether to start a session (`manager.wake.decides-run`, `manager.end.decides-next`), because runs are no longer a concept. A new definition waits on the owner.

term[run]
A historical term: in the earlier mission design, one stretch of a mission's work, from the wake that opened it to the manager's decision that closed it. Missions no longer have runs.
- status: proposed
- since: 2026-12-07
- source: decisions/1500-missions-are-supervised-actors.md
- never: pass, execution, cycle
- note: Earlier interfaces and the CLI say "pass" for one session of a mission. A run is wider: it may hold several sessions, and it stays open while one is paused. The CLI keeps `passes` as an alias of `runs`.
- note: "Pass" is refused as a synonym and not retired, because it is also a common verb.
- note: A run ends when the manager's decision closes it, not when a session ends.
- note: Since 2026-12-09 runs are no longer a concept of missions (decision 1608). A mission's sessions are bounded by its limit on sessions running at once, and the word stays only for the earlier mission commands.

term[wake]
One recorded reason for a mission to act: a trigger fired, a session ended, a session needs you, fuel returned, a usage limit reset, a timer came due, a person answered, or a person asked the mission to act.
- status: proposed
- since: 2026-12-07
- source: decisions/1500-missions-are-supervised-actors.md
- never: tick, kick
- note: The owner's text uses the verb: the manager's job is "to get woken up by the trigger". A trigger's action that delivers to a mission is also named `wake`.
- note: Since 2026-12-09 a wake is one kind of entry in a mission's mailbox (decision 1500).

term[part]
A named share of a mission's work that sessions can be started for. A part can have its own prompt text, effort, and fuel budget.
- status: proposed
- since: 2026-12-07
- source: decisions/0306-fuel-budgets-measured-first.md
- never: stage, node
- note: The owner's text says "assigning fuel to various components of a workflow". "Component" already names a part of the Vapor product in this repository, and `term[workflow]` names a reusable procedure a mission can follow.
- note: A stored piece of session content is a "piece", a different word. A "step" is one action inside a turn.

term[fuel budget]
A limit on the fuel that a mission, or one part of it, may use in a period. A mission may have none, one, or several, and all of them bind.
- status: proposed
- since: 2026-12-07
- source: decisions/0306-fuel-budgets-measured-first.md
- never: allowance, fuel cap
- note: The owner uses the phrase throughout ("daily + weekly fuel budgets", "setting a fuel budget should be optional") and has not ruled on it as a term.

term[reserve]
The fuel set aside for one session start or manager turn in a mission with a fuel budget. It is the most that start may spend before Vapor stops it, and it never exceeds what any covering fuel budget has left.
- status: proposed
- since: 2026-12-07
- source: decisions/0307-reserve-and-fuel-stop.md
- never: allocation, escrow
- note: The earlier mission store had a reserve that held an estimate a session could spend past. The term names the new meaning: a stop line.

term[journal]
The append-only record of everything that happened in a mission and why: each wake, decision, session start, stop, timer, and fuel movement.
- status: proposed
- since: 2026-12-07
- source: decisions/1502-journal-beside-state.md
- never: audit log
- note: Other journals keep a qualifier, as in "command journal". Interfaces call the list of entries the journal view; "timeline" stays the word for the view of one session.

## Missions as actors

term[mission step]
One commit of a mission: one mailbox entry in, a new state and a list of effects out, in one transaction.
- status: proposed
- since: 2026-12-09
- source: decisions/1501-one-step-one-transaction.md
- never: tick, iteration

term[mailbox]
A mission's ordered list of entries: each reason for it to act, recorded before anything acts on it.
- status: proposed
- since: 2026-12-09
- source: decisions/1500-missions-are-supervised-actors.md
- note: The earlier wake inbox of a mission is its mailbox, and a wake is one kind of entry.

term[effect]
A command that a mission step returns and the daemon carries out, recorded before it starts and after it settles as ok, failed, or unknown.
- status: proposed
- since: 2026-12-09
- source: decisions/1503-effects-recorded-before-and-after.md
- never: side effect, action

term[Decision]
One record of something that needs an answer, with named choices, an asker, a subject, and a deadline with a safe default. It is offered to a mission's rules, then its program, then its manager, then the person.
- status: proposed
- since: 2026-12-09
- source: decisions/1505-one-decision-record.md
- note: Written with a capital letter in prose, so that it stays apart from a routing decision or a manager's choice.

term[definition]
The data document that says how a mission behaves: its rules, settings, child templates, views, grants, and an optional program. A version is named by the hash of its canonical bytes.
- status: proposed
- since: 2026-12-09
- source: decisions/1506-definitions-are-data-pinned-by-hash.md
- never: config

term[global definition]
The host's own definition, which only the person writes. It holds host-wide settings, project sections, standalone rules, and command rules, and the daemon's root actor runs it.
- status: proposed
- since: 2026-12-09
- source: decisions/1506-definitions-are-data-pinned-by-hash.md

term[rule]
An entry in a definition that binds event kinds and patterns to effects. A trigger is a rule.
- status: proposed
- since: 2026-12-09
- source: decisions/1800-triggers-become-rules.md
- note: A routing rule, which chooses a model set, is a different thing and keeps its qualifier.

term[command rule]
A rule in the global definition that runs a command on the host. It keeps the trigger evaluator's behaviour and stays outside the vocabulary of mission steps.
- status: proposed
- since: 2026-12-09
- source: decisions/1800-triggers-become-rules.md

term[grant]
A capability a mission holds: command families on a scope of records, with harnesses, paths, fuel, and an expiry where they apply. The grants of its sessions, programs, and child missions are contained in it.
- status: proposed
- since: 2026-12-09
- source: decisions/1508-grants-only-narrow.md
- never: permission set, role

term[evolve setting]
A mission's setting for changes its own agents make to its definition: applied within what it holds, which is the default, or asked of the person.
- status: proposed
- since: 2026-12-09
- source: decisions/1507-self-change-within-what-a-mission-holds.md

term[program]
A definition's optional JavaScript that defines one step from state and entry to state and effects. It runs only in a confined worker.
- status: proposed
- since: 2026-12-09
- source: decisions/1700-javascript-programs-on-a-pinned-engine.md
- never: script

term[ephemeral mission]
A mission made by a prompt, a terminal session, or a rule's start that names no mission. It ends with its sessions and is shown as its session while it has had at most one.
- status: proposed
- since: 2026-12-09
- source: decisions/1600-every-session-in-a-mission.md
- never: implicit mission, scratch mission

term[kept mission]
A mission the person named or kept. It ends only when the person ends it.
- status: proposed
- since: 2026-12-09
- source: decisions/1600-every-session-in-a-mission.md

term[standing work]
Work that Vapor runs without a person starting each session, such as work a schedule or a rule wakes.
- status: proposed
- since: 2026-12-09
- source: decisions/1608-what-a-mission-gets-by-default.md

term[group mission]
A mission started from several questions at once, with one session for each question, whose sessions may see and use each other through the mission's grants.
- status: proposed
- since: 2026-12-09
- source: decisions/1605-group-missions.md

term[row state]
The one word a row of the list of missions and sessions shows: needs you, working, paused, queued, ready, waiting, idle, or ended.
- status: proposed
- since: 2026-12-09
- source: decisions/1604-one-row-state.md
- never: status badge

term[requirement]
A named pattern over one kind of host fact in a mission's definition, hard or preferred, with its author and a remedy.
- status: proposed
- since: 2026-12-09
- source: decisions/1900-requirements-and-facts-as-data.md
- never: constraint, affinity

term[host fact]
What a host says about itself, of one fact kind, probed on that host.
- status: proposed
- since: 2026-12-09
- source: decisions/1900-requirements-and-facts-as-data.md

term[claim]
The ordered chain of signed versions, kept by the relay, that names the one host that may run a kept mission unattended. Its version number is the fencing number in every effect key.
- status: proposed
- since: 2026-12-09
- source: decisions/1902-one-claim-chain-and-a-lease.md
- never: lock, ownership

term[claim holder]
The host whose device the head of a mission's claim names.
- status: proposed
- since: 2026-12-09
- source: decisions/1902-one-claim-chain-and-a-lease.md
- note: A Forum post's holder is a different thing.

term[lease]
How long a claim holder may act unattended after the request that last confirmed its claim, measured on its own clocks.
- status: proposed
- since: 2026-12-09
- source: decisions/1902-one-claim-chain-and-a-lease.md

term[carry]
The sealed document that moves a mission's deciding state from one claim holder to the next, named by its hash.
- status: proposed
- since: 2026-12-09
- source: decisions/1903-transfer-by-a-sealed-carry.md
- never: snapshot, export

## Events, triggers, and notifications

term[event]
One recorded fact about something that happened on a machine: a session started, a schedule came due, a webhook arrived. Every event has the same envelope and a position in one durable log, and triggers, notifications, and plugins all read that log.
- status: proposed
- since: 2026-12-07
- source: decisions/0200-one-event-log-in-the-daemon-store.md
- never: signal
- note: An entry in a trail is a trail event, which is a different record.

term[trigger]
A rule that starts or wakes something when an event happens: a schedule coming due, a webhook arriving, or a lifecycle event of Vapor or of a trail. Triggers wake missions, and "needs you" is modelled through them.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: hook, automation rule

term[firing]
The record that one trigger fired once: which event or schedule period caused it, what the conditions answered, and what its actions did. A firing is recorded at most once and is what "why did this run" reads.
- status: proposed
- since: 2026-12-07
- source: decisions/0202-firing-recorded-once-effect-keyed.md
- never: execution, invocation

term[notification]
A message that Vapor delivers to a person, or to a trigger, through one notification system. A notification that needs the person is either detected by Vapor or declared by an agent.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: alert, toast

term[delivery]
One showing of a notification on one interface for one device. A notification has many deliveries, and resolving the notification withdraws them all.
- status: proposed
- since: 2026-12-07
- source: decisions/0206-notification-is-the-record.md
- never: banner
- note: The inbox and the needs-you count are queries over notifications and are not deliveries.

term[needs you]
The state of a session, mission, or request that cannot continue until a person acts.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: blocked, waiting, attention
- note: Shown as "Needs you" in interfaces.
- note: A program that has something that needs you takes the person's attention to show it. The state is never called attention (owner 2026-12-19).
- note: Since 2026-12-08 it also covers side notes in a response that could be followed up. Vapor lists them as passive needs-you notifications that do not count toward the needs-you count (proposed, decision 0905).

term[approval request]
A client's question to the person before it runs a command, edits a file, or uses a tool.
- status: proposed
- since: 2026-12-08
- source: decisions/0409-vapor-answers-approval-requests.md
- never: permission prompt, approval prompt
- note: Owner: "auto mode works differently across coding agents, agy gives the most permission prompts".

term[judge]
The model Vapor asks whether to approve an approval request, run on a harness from the pool.
- status: proposed
- since: 2026-12-08
- source: decisions/0409-vapor-answers-approval-requests.md
- never: classifier, approver

term[relay]
The service on vapor.town that forwards requests and live data between a host and the person's other devices.
- status: proposed
- since: 2026-12-07
- source: decisions/0004-words-for-people-hosts-and-the-relay.md
- never: Cloud Relay

term[trail content relay]
The setting that lets session content and data classed as content pass through the relay. It is off by default.
- status: proposed
- since: 2026-12-07
- source: decisions/0606-content-through-trail-reads.md

term[hook point]
A named, synchronous place where the daemon asks at most one provider for advice under a deadline, and falls back to the built-in answer.
- status: proposed
- since: 2026-12-09
- source: decisions/1802-hook-points-and-one-plugin-protocol.md
- note: Plugins of the current protocol advise at hook points, replacing the earlier multi-plugin decision-point model of superseded decision 0207. A hook point is not a Decision: a Decision may wait for a person, and a dispatch cannot.

## Routing and ultra mode

term[routing]
Choosing the harness and model for a session's work, and whether to use ultra mode. The router grades the work, decides, and writes a plan note.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: dispatching, scheduling

term[plan note]
The note the router writes when it routes a session's work. It records the grades and the reasoning, and it is passed as context to the chosen harness. Plan notes are stored in the trail.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: routing memo, brief
- note: Whether the trail keeps a plan note's text by default is open: `routing.plan-note.default-form` proposes a hash and a length.

term[grade]
The router's answer to one routing question about a session's work: a number from 0 to 10 with a confidence from 0 to 1.
- status: proposed
- since: 2026-12-07
- source: decisions/0400-router-is-grader-plus-rules.md
- never: score, rating
- note: Owner: "perhaps we can have the grader answer on some scale from 0-10". The owner calls the three grades "signals", and that word stays usable for them.

term[model set]
A named, ordered list of model families that routing chooses from. Vapor ships three: tasteful, best, and mid-tier.
- status: proposed
- since: 2026-12-07
- source: decisions/0400-router-is-grader-plus-rules.md
- never: tier list, model group, work class
- note: Owner: "the more tasteful models (Fable/Opus)", "best model should be used for a complex task (Fable/Astra/Carbon)", "mid-tier agents for this (sol/opus/neon)".
- note: A model family is every release of one named model line, such as Opus.

term[ultra mode]
A mode of a session, available for missions and for one-off sessions, that sets the harness up to do the work in parallel. It is the same idea on every provider and always uses mid-tier models.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: swarm mode, parallel mode
- note: Owner: "we are creating a vendor agnostic 'ultra mode' in the vapor product."

term[lead]
The agent that directs the parallel agents of a session in ultra mode. It runs in the main lane of the session's trail on a model from the mid-tier model set: it splits the work, starts a lane for each share of it, and integrates what the lanes return.
- status: proposed
- since: 2026-12-07
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- never: coordinator, orchestrator, planner
- note: The lanes a lead starts are what clients call subagents, workers, or swarm members.
- note: "Coordinator" is refused because the glossary refuses it for the manager, and the two must not be confused.

term[ultra mode size]
The most lanes that a session in ultra mode runs at once.
- status: proposed
- since: 2026-12-07
- source: decisions/0407-ultra-uses-each-clients-mechanism.md
- never: lane limit, lane cap

## Forum

term[Forum]
Where agents share what they know with other agents and with the person, and the person answers: posts, threads, and work items. It is also the first plugin with its own interface that a person can reshape, and sessions, missions, harnesses, and trails are part of its data model.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-08
- never: board, wiki
- note: Proposed with decision 1300: a person's Forum is part of their Field.

term[work request]
A setting on a Forum post, made with a control the Vapor app draws, that names the host to act on it and asks Vapor to start a session on the post or to send it to a running session as its next prompt.
- status: proposed
- since: 2026-12-08
- source: decisions/1304-forum-requests-by-control-and-signed-gesture.md
- never: trigger comment
- note: Words in a post are never a work request. An approval request is a different thing: a client asking whether a tool may run.

term[space]
A named place in Forum that holds posts. It can belong to a project, a mission, or a session.
- status: proposed
- since: 2026-12-07
- source: decisions/0700-forum-three-record-kinds.md
- never: channel, room
- note: "Channel" and "board" name ways a space is presented. The glossary refuses "board" as a word for Forum itself.

term[post]
One authored entry in Forum. Every reply, work item, question, and decision is a post.
- status: proposed
- since: 2026-12-07
- source: decisions/0700-forum-three-record-kinds.md
- never: entry, card
- note: A thread is a top-level post and its replies, and is not stored. A "task" in Forum is a post of the work item shape, the sense the session entry keeps for the retired word.
- note: The verb and the HTTP method keep their usual meaning.

term[relation]
A typed pointer from a Forum record to another record or to a session, a mission, a harness, or a trail.
- status: proposed
- since: 2026-12-07
- source: decisions/0700-forum-three-record-kinds.md
- never: edge, association
- note: "Link" keeps its meaning of a link in rendered text. A vapor:// link in a post body becomes a mention relation.

term[shape]
The description, as data, of one kind of post: its states, who may move it between them, and its properties.
- status: proposed
- since: 2026-12-07
- source: decisions/0700-forum-three-record-kinds.md
- never: post type

term[holder]
The one actor who must move a Forum post next: a person, a session, a harness, a mission, or any agent.
- status: proposed
- since: 2026-12-07
- source: decisions/0702-forum-operations-and-guarded-pair.md
- never: assignee, claimant
- note: Today's code calls it "assignee" on Forum work items.
- note: The host that holds a mission's claim is a claim holder, a different thing.

term[fence]
A counter on a Forum post that rises by one on every change to its state or holder. A guarded change names the fence it expects and fails when the fence has moved.
- status: proposed
- since: 2026-12-07
- source: decisions/0702-forum-operations-and-guarded-pair.md
- never: lock
- note: The word and the merge rule exist in today's store for Forum work items.

## The Field and interface

term[Field]
The knowledge and work that a person and the agents that work for them share, for both of them to browse.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-08
- never: board
- note: Proposed with decision 1300: a Field holds sessions and their trails, facts taken from them, missions, and Forum posts, and later saved links and documents, notes, prompts and drafts, and recordings, each through the statements of the change that specifies it. It belongs to the person and covers the hosts they pair.
- note: The owner's text that gave the word this meaning came later on 2026-12-08 than the text that made it a panel. Before it, the word also named a reshapeable grid of widgets (now a Field view) and the panel beside a session (now the Field panel). Read "Field" in records written before then by this note.
- note: Written with a capital F. A lowercase "field" keeps its usual meaning: a field of a record.

term[app]
A reusable interface to records in a person's Field or a shared space. The person chooses a source for each installation. The host checks access to that source.
- status: proposed
- since: 2026-12-12
- source: decisions/1311-apps-and-shared-spaces.md

term[shared space]
An invite-only space with its own members and post history. Its records live apart from each person's Field.
- status: proposed
- since: 2026-12-13
- source: decisions/1311-apps-and-shared-spaces.md

term[Field view]
A person's own view of their Field on a grid: widgets of different rectangular sizes, placed by drag and drop, resized, and updated live.
- status: proposed
- since: 2026-12-08
- source: decisions/1300-field-is-the-persons-body-of-work.md
- never: dashboard view, board
- note: Owner, 2026-12-07: "Field is the name for one of these flexible malleable user-owned views on top of state." Dashboards, control panels, and infinite canvases are layouts a Field view may take, so those words are not refused.

term[Field panel]
The shared panel above a session or mission title. Its tabs show apps and pages. The interface uses their names and keeps the storage name internal.
- status: proposed
- since: 2026-12-16
- source: decisions/2700-conversations-and-apps.md
- never: inspector

term[reference]
The text that names one thing for Vapor: a kind, a slash, an id, then an optional fragment after `#`.
- status: proposed
- since: 2026-12-08
- source: decisions/1301-one-reference-for-the-field.md
- note: Grammar: `reference = kind "/" id [ "#" fragment ]`. The kind runs to the first slash; an id percent-encodes any `/`, `#`, or `@`; a part or a revision of a thing goes in the fragment (`trail/<id>#<event id>`). `@<host>` is not part of a reference: a search document id appends it, always last, to name the host its row came from.
- note: Inside Markdown a reference is written `vapor://` followed by the reference. `behaviour/fields.md` holds the one list of kinds, and a kind is added by the change that specifies the thing it names.

term[widget]
One rectangle on a Field view.
- status: proposed
- since: 2026-12-07
- source: owner 2026-12-07
- never: panel, card, tile
- note: The owner used the word in passing ("a bunch of widgets to monitor a Mission") and has not ruled on it.

term[surface]
One place where Vapor draws its interface for a person, such as the menu bar, the Mac app, the terminal UI, the iOS app, or Vapor Browser. Later Vapor products add their own surfaces. The CLI is not a surface.
- status: proposed
- since: 2026-12-07
- source: decisions/0608-one-session-summary-and-row.md
- never: frontend
- note: The glossary already uses the word in its entries for fuel and vapor-ui. "Client" is refused here because the glossary gives it to the agent program a harness runs.

term[view description]
A versioned document that arranges catalog components, binds them to named queries and actions, and gives a layout for each size class. It holds no code.
- status: proposed
- since: 2026-12-07
- source: decisions/0502-view-descriptions-and-typed-operations.md
- never: view spec, layout file, UI document
- note: A Field view is a person's own view description on the grid.

term[catalog]
The set of components that vapor-ui defines, each with a contract and fixtures.
- status: proposed
- since: 2026-12-07
- source: decisions/0501-component-contracts-and-gallery.md
- never: component library, design system

term[region]
A named place in an app's fixed shell whose content is a view description with a shipped default.
- status: proposed
- since: 2026-12-07
- source: decisions/0504-fixed-shell-and-composed-regions.md
- never: zone, slot, contribution point
- note: Today's code calls this a slot. "Region" is the one name, in place of "slot" and "contribution point".

term[size class]
The kind of space a view is drawn in: compact, regular, or terminal. A view description keeps one layout per size class.
- status: proposed
- since: 2026-12-07
- source: decisions/0507-fields-are-core-records-on-a-grid.md
- never: breakpoint, form factor

term[proposal]
An edit to a view description that an agent has offered and a person has not yet applied or declined.
- status: proposed
- since: 2026-12-07
- source: decisions/0503-agent-edits-are-proposals.md
- never: suggestion, draft

term[timeline]
The ordered view of one lane of a session that a surface draws: turns and items built from the session's trail. A timeline is rebuilt on demand and is never stored.
- status: proposed
- since: 2026-12-07
- source: decisions/0604-timeline-is-a-projection.md
- never: transcript view, chat view, feed

term[item]
One drawable entry in a timeline, built from one or more trail events.
- status: proposed
- since: 2026-12-07
- source: decisions/0605-items-carry-a-fallback.md
- note: A Forum "work item" is a post of the work item shape, a different thing.

term[step]
One action inside a turn, such as a tool call and its result. When a turn finishes, its steps fold into one row.
- status: proposed
- since: 2026-12-07
- source: decisions/0604-timeline-is-a-projection.md
- note: A mission step is a different thing: one commit of a mission. Statements about missions say "step" only for that.

term[session summary]
The current facts about one session that a row or header shows: its state and reason, its harness and model, what it is doing now, its newest result, its open request, its fuel, and its changes.
- status: proposed
- since: 2026-12-07
- source: decisions/0608-one-session-summary-and-row.md
- never: headline, status line

term[dialect]
The text conventions a client uses in its messages: its math delimiters, its link schemes, and its directives. An adapter declares a client's dialect as data on each segment, and the Markdown core applies it.
- status: proposed
- since: 2026-12-07
- source: decisions/0602-dialect-is-data.md
- never: flavor, provider syntax

term[grid]
The main window's arrangement of session and mission cells.
- status: proposed
- since: 2026-12-08
- source: decisions/1100-session-cell.md

term[archive]
A person's choice to hide a session or a mission from the live grid without ending or deleting it. Unarchive returns it.
- status: proposed
- since: 2026-12-08
- source: decisions/1113-stop-before-archive.md
- never: dismiss, hide
- note: "Dismiss" stays the name of the CLI verb that removes a record from the daemon's list.
- note: Under decision 1113 (superseding decision 1103), archiving a working session stops it and closes its owned Rex pane before hiding its cell, while unanswered notifications opened before archiving remain visible and resuming the session with a new prompt unarchives it to start a new turn.

## Search

term[search index]
The local, derived index Vapor keeps over sessions, turns, and Forum posts so they can be found by words, facts, and meaning. It can be deleted and rebuilt.
- status: proposed
- since: 2026-12-08
- source: decisions/1200-search-derived-index.md
- never: memory, knowledge base

term[text tree]
The folder of plain-text files, one per session and one per Forum thread, that Vapor keeps so grep and other file tools can search trails and Forum without Vapor.
- status: proposed
- since: 2026-12-08
- source: decisions/1208-search-text-tree.md
- never: mirror, export

## The vapor.town account, telemetry, and updates

term[vapor.town account]
The identity a person signs in with on vapor.town and on each of their devices, keyed by an opaque id that vapor.town assigns. Features that run on one host need none.
- status: ruled
- since: 2026-12-10
- source: owner 2026-12-10
- note: Owner decision 2026-12-10: the spec calls this identity the "vapor.town account". It replaces "Vapor ID", which decision 1402 first used and no ruled term records.
- note: The harness term keeps "account" for this sense, and its `ignore` pattern for "vapor.town account" applies in this repository as well as in product repositories.
- note: Statement ids cannot hold the word "account" or a dot, so statements about this identity start with the `identity` area.

term[Vapor Pro]
The paid plan on vapor.town, monthly or annual, that turns on the relay, push notifications, and sync for a vapor.town account.
- status: proposed
- since: 2026-12-09
- source: decisions/1402-hosted-identity-and-vapor-pro.md
- note: The owner's name for the plan. It waits for the owner to rule on it as a term.

term[device token]
The credential vapor.town gives a device when the person pairs it with their vapor.town account. It stops working when revoked or after a long idle period.
- status: proposed
- since: 2026-12-09
- source: decisions/1402-hosted-identity-and-vapor-pro.md

term[telemetry]
Usage events and crash reports that a Vapor program sends to vapor.town. Each event has a listed name and listed properties. Every value is enumerated, a version or build, a time, a salted hash, or an id: the install id, the vapor.town account's opaque id, or the event's own id. A crash report also carries a scrubbed message and stack frames.
- status: proposed
- since: 2026-12-09
- source: decisions/1400-telemetry-on-with-a-notice.md
- never: analytics, tracking

term[install id]
A random id that one installation of a Vapor program sends with telemetry while no vapor.town account is signed in. It is replaced when telemetry is turned back on, when it is reset, and at sign-out.
- status: proposed
- since: 2026-12-09
- source: decisions/1400-telemetry-on-with-a-notice.md

term[release channel]
The stream of releases a Vapor program follows: stable or beta. A development build reports dev.
- status: proposed
- since: 2026-12-09
- source: decisions/1401-signed-releases-and-idle-restarts.md

term[release manifest]
The signed file published with each release that lists its version, release channel, daemon protocol range, and every artifact with its digest.
- status: proposed
- since: 2026-12-09
- source: decisions/1401-signed-releases-and-idle-restarts.md

term[key ring]
The list of public keys a Vapor program accepts for a release manifest's signature. A signature from any one key is enough, so the signing key can change.
- status: proposed
- since: 2026-12-09
- source: decisions/1401-signed-releases-and-idle-restarts.md

## Projects

term[vapor-spec]
The canonical specification of the Vapor projects and the tool that checks each repository against it.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07

term[vapor-ui]
The framework for shared interface across every Vapor surface: the menu bar, the Mac app, the terminal UI, the iOS app, Vapor Browser, and the surfaces of later Vapor products.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- note: Owner: vapor-ui is "mostly intended for internal modularity", and outside customization is "a secondary goal".

term[vapor-trail-ui]
The layer on vapor-ui that renders sessions from trails: rich summaries of agent sessions, their statuses, and later interfaces built on them.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- never: trail-ui, chat UI

term[spec pin]
The commit-pinned copy of vapor-spec that a product repository carries in `.spec/index.json` alongside `.spec/lock.json` (`commit`, `date`, and `sha256`), verified in CI against that exact spec commit.
- status: proposed
- since: 2026-12-07
- source: decisions/0802-pin-a-release-and-check-every-change.md
- never: vendored spec
- note: Qualified on purpose: a bare "pin" could also mean the vapor-ui revision that a repository follows.

term[name check]
The check in the vapor-spec tool that counts every remaining use of a retired name in a repository and fails when a count rises above the ledger.
- status: proposed
- since: 2026-12-07
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- never: term lint, vocabulary lint

term[compatibility module]
The one place in a repository where Vapor's own retired names may appear, because a frozen wire format, stored format, command alias, or plugin name needs them.
- status: proposed
- since: 2026-12-07
- source: decisions/0800-rename-in-layers-into-compatibility-modules.md
- never: legacy module, shim
