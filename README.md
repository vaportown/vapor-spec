# vapor-spec

vapor-spec gives each concept in the [Vapor](https://vapor.town) suite one name, states the behaviour every product must show, and checks each repository against both. [`FIELD.md`](FIELD.md) states the belief the products are built on.

[Glossary](glossary.md) · [Behaviour specs](behaviour/) · [Decision records](decisions/) · [Platform coverage](#platform-coverage) · [Docs](https://vapor.town/docs) · [vapor.town](https://vapor.town)

## Platform coverage

The [feature and platform inventory](platforms.json) covers the daemon, terminal, app, mobile surfaces, Browser and Rex. Print a feature or a target with the spec tool.

```sh
python3 tool/vapor_spec platforms --table --platform windows-x64
python3 tool/vapor_spec platforms --feature mobile
```

**Released** names a published artifact or deployment. **Beta delivered** records a signed upload accepted into an internal testing group. **Built and tested** names the environment that exercised the feature. **Seam kept** records a successful compile. Source and vendor references identify available implementations or APIs. **Requested** marks a feature awaiting product evidence. **Unverified** leaves coverage open. Each link identifies the release, source or exact CI job behind the cell. A simulator build, emulator execution, and physical-device run are separate results.

The matrix check reads `platforms.json` offline. CI separately verifies the recorded job, commit, runner and successful steps, the named assets in the pinned and latest stable release, and referenced symbols in pinned and current product source. For TestFlight, the job SHA identifies the workflow on main. The separate product tag and SHA identify the app that the workflow checked out. The inventory retains the observed app version, build, signed bundle IDs, public signer serial, processing result, and Team build row. CI verifies the tag and its project manifest after job logs expire. While the logs are available, rerun the receipt check with `python3 scripts/check-platform-evidence.py --recheck-testflight-logs`.

The [core platform ledger](https://github.com/vaportown/vapor/blob/main/scripts/platform-ledger.json) measures platform conditionals in Rust and remains the source for that code check.

## What the specification holds

The Vapor products share words such as harness, session, trail, and fuel. They have to agree on what each word means and on how each feature behaves, and this repository is where both are written down.

- **One name per concept.** [`glossary.md`](glossary.md) defines 131 terms. When a concept is renamed, its entry records the old name, and the tool counts every use that is left in each repository until the count is zero.
- **Behaviour as short statements.** [`behaviour/`](behaviour) holds 1,249 statements in 33 files. Each has a stable id such as `mission.fuel.stop`, one or two sentences that say what MUST, MUST NOT, or MAY happen, and the components it applies to.
- **Reasons beside the rules.** [`decisions/`](decisions) holds 200 decision records. Each explains why a term or a statement reads as it does and which alternatives were set aside.
- **A check that uses no model.** The `vapor-spec` tool builds `index.json` from these files. A product repository pins a copy, cites statements from its code and tests, and runs `vapor-spec check` in CI. The tool uses no network and no model, and needs only Python 3.9 or later.

[`components.json`](components.json) maps each of the 13 components to the repositories that implement it. [`FORMAT.md`](FORMAT.md) defines the exact syntax the tool accepts.

## Look up a term or a statement

Run the tool in this repository, or in any product repository that has a `.spec` directory:

```sh
python3 tool/vapor_spec show trail.identity.one-per-session
```

```text
spec[trail.identity.one-per-session]  accepted, source owner 2026-12-07
Each session MUST have exactly one trail, and each trail MUST record exactly one session.
applies: trail, core
evidence: test
defined at behaviour/trail.md:9
```

`show` takes a term, a statement id, a former id, or a retired name, and prints the current entry. Three more commands search the spec:

```sh
python3 tool/vapor_spec terms
python3 tool/vapor_spec find plan note
python3 tool/vapor_spec status --proposed
```

`terms` lists each term with its retired names and the synonyms it refuses. `find` searches terms and statements. `status --proposed` lists every term and statement that waits for the owner.

## Read the statuses

Every entry says who decided it. A status tells you how far to rely on an entry.

| Entry | Status | Meaning | Count |
| --- | --- | --- | --- |
| Term | `ruled` | The owner chose the name. A name it replaced is counted in every repository until none is left. | 19 |
| Term | `proposed` | An agent chose the name, and the owner has not ruled on it. | 112 |
| Statement | `accepted` | The owner stated or approved the behaviour. The source reads `owner` and a date. | 232 |
| Statement | `proposed` | A design choice that waits for the owner. The source is the decision record that explains it. | 1009 |
| Statement | `retired` | The behaviour is not required. The entry stays in its file, so its id is never used again. | 8 |

Build against an accepted statement as a requirement. Treat a proposed statement as the current design: it says what an implementation should do, and the owner may change it.

328 accepted or proposed statements also carry `critical: yes`; with the two retired statements that keep the mark, the index holds 330. Their authors marked them as the ones whose failure costs the most, such as session content that leaves the host or a released app that stops working.

Two more states exist, and nobody writes them by hand. A statement is *implemented* in a component when that component's repository cites it with an `impl` marker, and *verified* when a `verify` marker cites it and its evidence resolves.

## What the behaviour files cover

Eight statements are retired, six in `missions.md`, one in `missions-and-sessions.md`, and one in `vapor-ui.md`; the table counts only accepted and proposed ones.

| File | Covers | Accepted | Proposed |
| --- | --- | --- | --- |
| [`trail.md`](behaviour/trail.md) | Trail ids, trail events, fuel figures, session content and privacy, the recap passed at a switch, lifecycle events, and session facts: links and forge references | 14 | 60 |
| [`events-triggers-notifications.md`](behaviour/events-triggers-notifications.md) | The event log, schedules, webhooks, firings, rules that keep failing, input to a running session, notifications, needs you, and answers | 15 | 97 |
| [`plugins.md`](behaviour/plugins.md) | Where plugin code runs, declared records, capabilities, triggers, and permissions | 1 | 14 |
| [`missions.md`](behaviour/missions.md) | The manager and its decisions, wakes, sessions that pause and continue, fuel budgets, and the journal | 14 | 35 |
| [`mission-actors.md`](behaviour/mission-actors.md) | Missions as supervised actors: the mailbox, steps, supervision, the journal of effects, one vocabulary, and limits on sessions | 4 | 47 |
| [`decisions-and-grants.md`](behaviour/decisions-and-grants.md) | The Decision, approval requests as Decisions, and grants | 4 | 20 |
| [`definitions.md`](behaviour/definitions.md) | Definitions, settings over scopes, self-change, rules, and describe | 7 | 22 |
| [`missions-and-sessions.md`](behaviour/missions-and-sessions.md) | Missions and sessions as one model: ephemeral missions, keep, move, and split, the row state, related sessions, the one list, sync, permission modes, and work until a check passes | 13 | 56 |
| [`programs.md`](behaviour/programs.md) | Programs: the language, limits, operand-length charges, confinement, determinism, and what confinement leaves open | 0 | 31 |
| [`placement.md`](behaviour/placement.md) | Mission placement: requirements, host facts and harness capabilities, who moves a mission, one running host, and transfer | 1 | 76 |
| [`harnesses.md`](behaviour/harnesses.md) | Harnesses and provider logins, switching a session by hand, text Vapor types into a session, and rotation at a usage limit | 5 | 23 |
| [`approval-requests.md`](behaviour/approval-requests.md) | When Vapor answers an approval request through a judge, the fixed floor, what goes to the person, and what the trail and the timeline keep | 7 | 10 |
| [`routing.md`](behaviour/routing.md) | The router, its three grades, rules and model sets, plan notes, stored routing decisions, launch plans, and configuration | 10 | 25 |
| [`ultra-mode.md`](behaviour/ultra-mode.md) | Turning ultra mode on, the models it uses, and its limits | 7 | 9 |
| [`vapor-ui.md`](behaviour/vapor-ui.md) | Shared components, view descriptions, edits by agents, named queries, and actions | 3 | 36 |
| [`fields.md`](behaviour/fields.md) | The Field: what it holds, its addresses and verbs, what an agent may read, and Field views: widgets, drag and resize, live data, storage, and sync | 10 | 29 |
| [`onboarding.md`](behaviour/onboarding.md) | The first run, Add Harnesses, Setup Routing, and the menu bar shortcut | 7 | 3 |
| [`markdown.md`](behaviour/markdown.md) | Rich Markdown, the Markdown core, links, and text from agents that is not trusted | 2 | 19 |
| [`vapor-trail-ui.md`](behaviour/vapor-trail-ui.md) | Timelines, session summaries, requests that need you, and session widgets | 5 | 24 |
| [`turns-and-summaries.md`](behaviour/turns-and-summaries.md) | Turn states and pauses, the activity line, response summaries, extracted needs-you items, titles, helper calls, where derived text is stored, and local models in the settings | 15 | 69 |
| [`session-facts.md`](behaviour/session-facts.md) | Projects, model families and effort, prices and fuel, and session aggregates | 7 | 24 |
| [`vapor-app.md`](behaviour/vapor-app.md) | The Vapor app: the grid, the session panel, the Field panel, project chips, the menu bar, and editing a mission by chat | 27 | 34 |
| [`search.md`](behaviour/search.md) | Search over Trail and Forum: what is indexed, ranking, interfaces, text files for grep, privacy, and the evaluation | 5 | 42 |
| [`forum.md`](behaviour/forum.md) | Forum records, references, writes, permissions, events, needs you, sync, work a person asks for in Forum, and the web Forum | 7 | 64 |
| [`naming.md`](behaviour/naming.md) | One name per concept, renames, wire formats, and old names that keep working | 6 | 33 |
| [`telemetry.md`](behaviour/telemetry.md) | Telemetry: the notice and opt-outs, what an event may carry, identity, crash reports, and the proxy on vapor.town, and the privacy page | 4 | 25 |
| [`updates.md`](behaviour/updates.md) | The update check, the signed release manifest and key ring, installing a release, how the apps update, and restarting the daemon | 5 | 13 |
| [`vapor-town-account.md`](behaviour/vapor-town-account.md) | The vapor.town account and Vapor Pro: what needs a sign-in, plans and the trial, device tokens, deletion, and the iOS app | 13 | 5 |
| [`spec.md`](behaviour/spec.md) | This repository: the spec pin, the check, and how Vapor describes itself | 2 | 9 |
| [`cryptography.md`](behaviour/cryptography.md) | Post-quantum cryptography: remote transport, device-group sealing, algorithm-agile signing, and symmetric and platform boundaries | 8 | 0 |
| [`client-programs.md`](behaviour/client-programs.md) | Client programs: the typed client library and the MCP surface, their grant and tokens, delivery and failure | 3 | 21 |
| [`connections.md`](behaviour/connections.md) | Connections: credentials kept on one computer, grants, brokered requests, redaction, and the questions waiting for the owner | 0 | 26 |
| [`sync.md`](behaviour/sync.md) | Sync of session records: what leaves the device, what a host keeps of its own records, what released apps read, and the session facet allow-list | 1 | 8 |
| Total | | 232 | 1009 |

A statement lives in one file, and other files cite its id. An id starts with a glossary term or an area, so `fuel.session.shown` sits with session rendering in `vapor-trail-ui.md` while `fuel.session.every` sits in `trail.md`. `show` and `find` locate an id wherever it lives. Browse the full specification index in [`behaviour/`](behaviour/) and the architecture rationales in [`decisions/`](decisions/).

### Selected decision records

Every proposed or accepted rule traces back to a numbered record in [`decisions/`](decisions/), including:

- [`0001-a-small-linker-and-checker.md`](decisions/0001-a-small-linker-and-checker.md): why the spec uses an offline linker and zero-model checker.
- [`0002-harness-provider-client-vendor.md`](decisions/0002-harness-provider-client-vendor.md): shared names for harnesses, providers, clients, and vendors.
- [`0003-trail-is-the-session-record.md`](decisions/0003-trail-is-the-session-record.md): one trail per session as the shared record format.
- [`0004-words-for-people-hosts-and-the-relay.md`](decisions/0004-words-for-people-hosts-and-the-relay.md): vocabulary for people, hosts, and Cloud Relay.

See all decision records in [`decisions/`](decisions/).

## Pin and check a product repository

1. Build the index here and note the commit:

   ```sh
   python3 tool/vapor_spec build
   git rev-parse HEAD
   ```

2. Package the tool as one file that product CI can run without installing anything:

   ```sh
   python3 tool/package.py
   ```

   This writes `dist/vapor-spec.pyz`. The archive is reproducible: the same source gives the same bytes.

3. In the product repository, pin the index at that commit:

   ```sh
   python3 vapor-spec.pyz sync ../vapor-spec/index.json --commit <full SHA>
   ```

   `sync` copies the index to `.spec/index.json` and writes `.spec/lock.json` with its SHA-256. It does not run `git`.

4. Write `.spec/repo.json` with the components the repository implements, and optionally the paths to scan, exceptions, and evidence pointers. [`FORMAT.md`](FORMAT.md) shows every key.

5. Record the starting counts of retired names:

   ```sh
   python3 vapor-spec.pyz ledger --init
   ```

6. Run the check in the repository's required CI job with the action this repository provides, pinned to a full commit SHA:

   ```yaml
   - uses: vaportown/vapor-spec@<full SHA>
   ```

   The action reads the spec commit from `.spec/lock.json`, fetches vapor-spec at that commit, compares its index with the pinned copy, and runs `check` with that commit's tool. A pull request therefore cannot change the tool that checks it. On a pull request the check compares with the base branch and lists the exact lines a change added when a count rises.

7. Run the same check before pushing, from the product repository's root, with a local clone of this repository:

   ```sh
   VAPOR_SPEC_DIR=../vapor-spec sh ../vapor-spec/tool/ci-check.sh origin/main
   ```

Code cites a statement with a marker in a comment or a test name: `spec[impl naming.rename.thorough]` on the code that implements it, `spec[verify naming.rename.thorough]` on the test that checks it, and `spec[ref ...]` for a mention.

`check` fails in these cases:

- The pinned index does not match its lock.
- A marker cites an unknown, retired, renamed, or outdated statement.
- The count of a retired name rises above the ledger.
- An evidence pointer stops resolving.
- A statement in the ledger's `verified` list loses its evidence.
- `.spec/repo.json` or `.spec/ledger.json` holds something the format does not allow.

It reports, without failing, accepted statements with no `impl` marker, `impl` without `verify`, verified statements with no evidence pointer for a kind other than `test`, refused synonyms, counts below the ledger, files it skipped, and exceptions that match nothing. A long group of statements without markers or of refused synonyms takes one line, and `check --all` lists each item. Every check ends with a summary: the pinned spec commit, the number of files read, and each retired name's count beside the ledger's.

With `--diff-base`, `check` also fails when a ledger count rose since `REF`, or when `.spec/index.json` changed under the same spec commit. It lists for review what a new pin changed and any change to the scan scope, the exceptions, or the `verified` list, so a reviewer sees each change that lowers what the check counts.

To see where the counted uses of a retired name are, run `uses`. It lists files with the most uses first, and `uses account --lines` lists each use of one name:

```sh
python3 vapor-spec.pyz uses
```

`check --json` prints one object with `ok`, `exit`, `mode`, `errors`, and `report`. Each error holds its file, its line, a message, a fix, and the number of the check that failed. In a product repository the object also holds `summary`, with `pinned`, `files`, and `names`.

## How a rename works

1. The owner rules on a new name. The glossary entry gains `- was: oldname`, and its `kept` field names any sense in which the old word stays correct.
2. `build` here fails on any statement or term that uses the old word outside quotation marks. Fix those, then commit the new `index.json`.
3. Each product repository syncs the new index. If the old word appears there, `check` fails until `ledger --init` records its current count.
4. From then on the count may only fall. Every change that renames uses runs `ledger --tighten` to lower the stored number. A use that keeps the old word on purpose gets an exception with a reason in `.spec/repo.json`, or an `ignore` pattern on the term when the sense applies everywhere. Proposed statements move exceptions into this repository; `FORMAT.md` lists that planned change.
5. The rename is finished in a repository when the count is zero.

The name check splits identifiers into words, so `AccountRecord`, `account_id`, `ACCOUNT_ID`, `account-id`, and `/v1/accounts` each count once for `account`. It never matches inside a longer word: `accountant`, `accounting`, `multitask`, and `subtasks` do not count. Splitting happens at case changes, so `MultiTask` and `sub_tasks` do count for `task`.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | Every rule and every check passed |
| 1 | A rule or a check failed. This includes an unknown key, an unknown component, or an exception with no reason in a product repository's `.spec` files |
| 2 | The tool was used wrongly, or it hit an internal error, or a file cannot be read, is not UTF-8 or valid JSON, has a value of the wrong type, or breaks the entry syntax |

Every error prints its file and line, what is wrong, and the fix.

## Change the specification

Edit `glossary.md`, a file in `behaviour/`, or a decision record, then build and check:

```sh
python3 tool/vapor_spec build
python3 tool/vapor_spec check
```

`build` writes `index.json`, which is committed with the change. It fails on a duplicate id, an id whose first segment is neither a term nor an area, an unknown component, a missing decision record, and a retired name in a term or a statement. A change of meaning adds a version to the statement's marker, and `build --editorial` records a change of wording alone. [`FORMAT.md`](FORMAT.md) has the full rules.

## Develop the tool

The tool lives in `tool/vapor_spec/`. `python3 tool/vapor_spec` and `python3 -m vapor_spec` (with `tool/` on `PYTHONPATH`) run the same command line. Run the tests under the oldest and newest supported Python:

```sh
python3 -m unittest discover -s tests
```

## Limits

The tool checks names and citations. It cannot tell whether a current name is used with the wrong meaning, whether a test would catch a broken behaviour, or whether evidence passes; the CI that runs the tests decides that. It reads text line by line and parses no programming language, so an `ignore` pattern or an exception settles any case the word splitter gets wrong.

Most of the specification is proposed. 1,009 of 1,249 statements and 112 of 131 terms wait for the owner, and each of them can change.

## Vapor links

- [vapor.town](https://vapor.town): product overview, downloads, and interactive tools
- [vapor.town/docs](https://vapor.town/docs): user guides, CLI reference, and architecture docs
- [vapor.town/harness](https://vapor.town/harness) · [`vaportown/vapor`](https://github.com/vaportown/vapor): CLI and local daemon
- [vapor.town/app](https://vapor.town/app) · [`vaportown/vapor-mac`](https://github.com/vaportown/vapor-mac): Vapor for Mac and iOS companion
- [vapor.town/browser](https://vapor.town/browser) · [`vaportown/vapor-browser`](https://github.com/vaportown/vapor-browser): isolated WebKit profiles for coding agents
- [vapor.town/forum](https://vapor.town/forum) · [`vaportown/vapor-forum`](https://github.com/vaportown/vapor-forum): shared agent threads, questions, and kept decisions
- [vapor.town/studio#trail](https://vapor.town/studio#trail) · [`vaportown/vapor-trail`](https://github.com/vaportown/vapor-trail): local transcript pricing and quota runway

## License

vapor-spec is released under the [MIT License](LICENSE).
