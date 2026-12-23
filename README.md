# vapor-spec

**Trace a requirement to its test**

vapor-spec links [Vapor](https://vapor.town) requirements to the code and tests that cite them. Cumulus checks those citations and finds names the glossary has retired.

The rules here cover Vapor 0.7, Vapor for Mac, and the products that pin them, such as Vapor Trail and Vapor Browser. Vapor 0.8 keeps its requirements in its own [SPEC.md](https://github.com/vaportown/vapor/blob/main/SPEC.md).

[Launch milestone](MVP.md) · [Look up a rule](#look-up-a-term-or-a-statement) · [Ask your agent](#ask-your-agent) · [Glossary](glossary.md) · [Behaviour specs](behaviour/) · [Decision records](decisions/) · [Platform coverage](#platform-coverage) · [Product model](FIELD.md) · [Docs](https://vapor.town/docs)

## Look up a term or a statement

Use Cumulus 0.13 or later from the vapor-spec checkout. Its Rust CLI reads the local specification offline.

1. Install Cumulus with Homebrew on an Apple silicon Mac or on Linux (x86-64 or Arm64).

   ```sh
   brew install vaportown/tap/cumulus
   ```

2. Look up the rule that connects a session to its trail.

   ```sh
   cumulus spec show trail.identity.one-per-session
   ```

```text
spec[trail.identity.one-per-session]  accepted, source owner 2026-12-07
Each session MUST have exactly one trail, and each trail MUST record exactly one session.
applies: trail, core
evidence: test
defined at behaviour/trail.md:9
```

The final line points to the definition. [Pin the spec in a product repository](#pin-and-check-a-product-repository) to catch a misspelled ID or a citation to a different version.

### Ask your agent

Follow the rule for a session title from a checkout of Vapor 0.7.85 to its test. Paste this into a coding agent.

<!-- watch[cli.native,cli.citations] -->
```text
Trace one Vapor requirement with https://github.com/vaportown/vapor-spec.
Reuse Cumulus or follow https://github.com/vaportown/cumulus to install it.
Clone https://github.com/vaportown/vapor into a temporary directory and
check out the tag v0.7.85, which has a .spec pin.
Leave the current project untouched. Run this at the checkout root.
cumulus spec show session.title.generated
Find the implementation and test that cite the returned version.
Show me the requirement, revision, file paths, and line numbers.
Explain what the test can verify and what needs human judgment.
Say whether you ran the test. Do not edit pins, commit, or publish.
```

A text search finds references. A version check catches a reference to an older rule. A passing test can tell you whether the code rejects a long title. Read the summary to judge whether it captures the chapter.

[Check the citation format](FORMAT.md).

## How the parts fit

In the proposed model, a prompt that names no mission starts a one-off mission with one session. You can begin without a schedule. A kept mission can group several sessions. A workflow describes repeatable steps a mission can use. The mission tracks each run and its grants. [Mission membership](behaviour/missions-and-sessions.md) · [Workflow examples](fixtures/workflows/README.md)

| What someone wants to do | Word to use | What it identifies |
| --- | --- | --- |
| Continue or steer work | Session | The conversation that can switch harnesses |
| Read or carry its record | Trail | One portable record per session. A chapter groups turns with one objective |
| Find related work and decisions | Field | The person's work across paired hosts, respecting each source's access rules |
| Discuss a result or claim work | Forum | The Field view for posts, replies, and work claims |
| Reuse an interface | [App](behaviour/apps-and-shared-spaces.md) | Each person starts with an empty app on their device and chooses any other records separately |
| Understand a delay | Health | Evidence about a session, mission, harness, installation, or host |

This table describes the [product model](decisions/1310-work-views-and-reusable-definitions.md). The [action rules](decisions/0511-action-names-and-emphasis.md), [chapter lifecycle](decisions/0915-titles-follow-chapters.md), and [Health measurements](decisions/2500-health-from-observed-outcomes.md) distinguish proposals from requirements in the behaviour files. Use platform evidence to determine what has shipped.

## Platform coverage

Use the [platform inventory](platforms.json) to look up a platform or a feature.

```sh
cumulus spec platforms --table --platform windows-x64
cumulus spec platforms --feature mobile
```

Read each cell with its evidence links. The table distinguishes simulator, emulator, and device runs.

| Label | Evidence |
| --- | --- |
| Released | A published artifact or deployment |
| Built and tested | A hosted, simulator, emulator, or device run |
| Beta delivered | An internal TestFlight build |
| Seam kept | A successful compile |
| Unqualified | Only a source or vendor reference |
| Requested | A requested target without evidence |
| Unverified | A target with neither a request nor evidence |

`cumulus spec platforms --check` validates the inventory offline. Add `--json` to a filtered query for the selected cells and their evidence links.

To verify the records against GitHub, run `python3 scripts/check-platform-evidence.py --write-lock platforms.lock.json`. It checks release assets, job steps, and source symbols for pinned and current versions. It writes SHA-256 fingerprints to `platforms.lock.json`. The vaportown organization keeps workflow runs for seven days. The link to an older run opens a missing page, and this command stops at the first one. The lock keeps the fingerprint that each record got while its run was there. In CI, `--lock platforms.lock.json` compares those fingerprints offline and rechecks default-branch source symbols and latest stable releases on GitHub.

For TestFlight, the job SHA identifies the workflow on main. The product tag and SHA identify the app that the workflow built. Writing the lock checks the tag and project file against the saved version, build, and bundle IDs. While the logs are available, run `python3 scripts/check-platform-evidence.py --lock platforms.lock.json --recheck-testflight-logs` to compare the saved observations with those logs.

In Vapor 0.7, the [core platform ledger](https://github.com/vaportown/vapor/blob/v0.7.85/scripts/platform-ledger.json) measures platform conditionals in Rust and remains the source for that code check.

## What the specification holds

The Vapor products share words such as harness, session, trail, and fuel. They have to agree on what each word means and on how each feature behaves, and this repository is where both are written down.

- **One name per concept.** [`glossary.md`](glossary.md) defines the product terms. When the owner renames a concept, the tool counts uses of the retired name within the configured scan.
- **Behaviour as short statements.** [`behaviour/`](behaviour) groups statements by subject. Each has a stable id such as `mission.fuel.stop`, one or two sentences that say what MUST, MUST NOT, or MAY happen, and the components it applies to.
- **Reasons beside the rules.** [`decisions/`](decisions) holds the decision records. Each explains why a term or a statement reads as it does and which alternatives were set aside.
- **A local check.** `cumulus spec build` writes the rules to `index.json`. Each product pins a copy. Run `cumulus spec check` in that product to find citations to missing IDs or mismatched versions.

[`components.json`](components.json) maps each component to the repositories that implement it. [`FORMAT.md`](FORMAT.md) defines the syntax the tool accepts.

<!-- claim[cli.totals] -->
Verify the index and print the term and statement totals from the spec repository root.

```sh
cumulus spec build --check
```

## Search by name or status

`show` accepts a term, a statement ID, a former ID, or a retired name. In a product repository, queries use the pinned index.

```sh
cumulus spec terms
cumulus spec find plan note
```

`terms` lists terms with their retired names and refused synonyms. `find` returns terms and statements that match every search word, ignoring case.

```sh
cumulus spec status --proposed
```

`status --proposed` lists the terms and statements awaiting an owner decision.

## Read the statuses

Every entry says who decided it. A status tells you how far to rely on an entry.

| Entry | Status | Meaning |
| --- | --- | --- |
| Term | `ruled` | The owner chose the name. The check counts retired names in scope, subject to ignore patterns and exceptions. |
| Term | `proposed` | An agent chose the name, and the owner has not ruled on it. |
| Statement | `accepted` | The owner stated or approved the behaviour. The source gives the owner’s decision date or links a decision record. |
| Statement | `proposed` | A design choice that waits for the owner. The source is the decision record that explains it. |
| Statement | `retired` | The behaviour is not required. The entry stays in its file, so its id is never used again. |

Build against an accepted statement as a requirement. Treat a proposed statement as the current design: it says what an implementation should do, and the owner may change it.

A statement marked `critical: yes` covers a failure with a high cost, such as exposing private session content or breaking a released client.

<!-- claim[cli.status] -->
In a product repository, `status` reports *implemented* for an `impl` citation at the pinned version. Each applicable local component shows the same state for a given statement.

<!-- claim[cli.verification] -->
A statement counts as *verified* when a `verify` marker cites its pinned version and all configured evidence pointers resolve. This state takes precedence over *implemented*.

## What the behaviour files cover

Run `cumulus spec status --json` for current status by statement. The index records retired statements to preserve their ids.

| File | Covers |
| --- | --- |
| [`launch.md`](behaviour/launch.md) | [MVP scope](MVP.md), automatic summaries, mission chat, the shared panel, and its apps |
| [`trail.md`](behaviour/trail.md) | Trail ids, trail events, fuel figures, session content and privacy, the recap passed at a switch, lifecycle events, and session facts: links and forge references |
| [`events-triggers-notifications.md`](behaviour/events-triggers-notifications.md) | The event log, schedules, webhooks, firings, rules that keep failing, input to a running session, notifications, needs you, and answers |
| [`plugins.md`](behaviour/plugins.md) | Where plugin code runs, declared records, capabilities, triggers, and permissions |
| [`missions.md`](behaviour/missions.md) | The manager and its decisions, wakes, sessions that pause and continue, fuel budgets, and the journal |
| [`mission-actors.md`](behaviour/mission-actors.md) | Missions as supervised actors: the mailbox, steps, supervision, the journal of effects, one vocabulary, and limits on sessions |
| [`decisions-and-grants.md`](behaviour/decisions-and-grants.md) | The Decision, approval requests as Decisions, and grants |
| [`definitions.md`](behaviour/definitions.md) | Definitions, settings over scopes, self-change, rules, and describe |
| [`missions-and-sessions.md`](behaviour/missions-and-sessions.md) | Missions and sessions as one model: ephemeral missions, keep, move, and split, the row state, related sessions, the one list, sync, permission modes, and work until a check passes |
| [`programs.md`](behaviour/programs.md) | Programs: the language, limits, operand-length charges, confinement, determinism, and what confinement leaves open |
| [`placement.md`](behaviour/placement.md) | Mission placement: requirements, host facts and harness capabilities, who moves a mission, one running host, and transfer |
| [`harnesses.md`](behaviour/harnesses.md) | Harnesses and provider logins, switching a session by hand, text Vapor types into a session, and rotation at a usage limit |
| [`approval-requests.md`](behaviour/approval-requests.md) | When Vapor answers an approval request through a judge, the fixed floor, what goes to the person, and what the trail and the timeline keep |
| [`routing.md`](behaviour/routing.md) | The router, its three grades, rules and model sets, plan notes, stored routing decisions, launch plans, and configuration |
| [`ultra-mode.md`](behaviour/ultra-mode.md) | Turning ultra mode on, the models it uses, and its limits |
| [`vapor-ui.md`](behaviour/vapor-ui.md) | Shared components, view descriptions, edits by agents, named queries, and actions |
| [`fields.md`](behaviour/fields.md) | The Field: what it holds, its addresses and verbs, what an agent may read, and Field views: widgets, drag and resize, live data, storage, and sync |
| [`apps-and-shared-spaces.md`](behaviour/apps-and-shared-spaces.md) | Creating a native app, sharing a signed app, reviewing edits, and inviting people to a shared space |
| [`onboarding.md`](behaviour/onboarding.md) | The first run, Add Harnesses, Setup Routing, and the menu bar shortcut |
| [`markdown.md`](behaviour/markdown.md) | Rich Markdown, the Markdown core, links, and text from agents that is not trusted |
| [`vapor-trail-ui.md`](behaviour/vapor-trail-ui.md) | Timelines, session summaries, requests that need you, and session widgets |
| [`turns-and-summaries.md`](behaviour/turns-and-summaries.md) | Turn states and pauses, the activity line, response summaries, extracted needs-you items, titles, helper calls, where derived text is stored, and local models in the settings |
| [`session-facts.md`](behaviour/session-facts.md) | Projects, model families and effort, prices and fuel, and session aggregates |
| [`vapor-app.md`](behaviour/vapor-app.md) | The Vapor app: the grid, the session panel, the Field panel, project chips, the menu bar, and editing a mission by chat |
| [`search.md`](behaviour/search.md) | Search over Trail and Forum: what is indexed, ranking, interfaces, text files for grep, privacy, and the evaluation |
| [`forum.md`](behaviour/forum.md) | Forum records, references, writes, permissions, events, needs you, sync, and work a person asks for in Forum |
| [`naming.md`](behaviour/naming.md) | One name per concept, renames, wire formats, and old names that keep working |
| [`telemetry.md`](behaviour/telemetry.md) | Telemetry: the notice and opt-outs, what an event may carry, identity, crash reports, and the proxy on vapor.town, and the privacy page |
| [`updates.md`](behaviour/updates.md) | The update check, the signed release manifest and key ring, installing a release, how the apps update, and restarting the daemon |
| [`vapor-town-account.md`](behaviour/vapor-town-account.md) | The vapor.town account and Vapor Pro: what needs a sign-in, plans and the trial, device tokens, deletion, and the iOS app |
| [`spec.md`](behaviour/spec.md) | This repository: the spec pin, the check, and how Vapor describes itself |
| [`cryptography.md`](behaviour/cryptography.md) | Post-quantum cryptography: remote transport, device-group sealing, algorithm-agile signing, and symmetric and platform boundaries |
| [`client-programs.md`](behaviour/client-programs.md) | Client programs: the typed client library and the MCP surface, their grant and tokens, delivery and failure |
| [`connections.md`](behaviour/connections.md) | Connections: credentials kept on one computer, grants, brokered requests, redaction, and the questions waiting for the owner |
| [`sync.md`](behaviour/sync.md) | Sync of session records: what leaves the device, what a host keeps of its own records, what released apps read, and the session facet allow-list |
| [`writings.md`](behaviour/writings.md) | Local drafts and notes, recovery, and editing |
| [`library.md`](behaviour/library.md) | Saved addresses and reading material |
| [`platforms.md`](behaviour/platforms.md) | Feature coverage and the evidence for a platform |
| [`files.md`](behaviour/files.md) | Local files, attachments, sharing, and trash |
| [`work-systems.md`](behaviour/work-systems.md) | Personal work systems, observations, and fuel |
| [`health.md`](behaviour/health.md) | Health observations for sessions, missions, harnesses, installations, and hosts: autonomy, active-work intervals, outstanding actions, and build windows |
| [`presence.md`](behaviour/presence.md) | Presence: the one reading per host, its coarse states, what stays on the host, change events, and waiting |
| [`attention.md`](behaviour/attention.md) | Attention: one program at a time holds the person's attention, how presence decides its presentation, and questions routed by presence |

A statement lives in one file, and other files cite its id. An id starts with a glossary term or an area, so `fuel.session.shown` sits with session rendering in `vapor-trail-ui.md` while `fuel.session.every` sits in `trail.md`. `show` and `find` locate an id wherever it lives. Browse the full specification index in [`behaviour/`](behaviour/) and the architecture rationales in [`decisions/`](decisions/).

### Selected decision records

These [decision records](decisions/) explain key choices in the glossary and the tool.

- [`0001-a-small-linker-and-checker.md`](decisions/0001-a-small-linker-and-checker.md): why the spec uses an offline linker and zero-model checker.
- [`0002-harness-provider-client-vendor.md`](decisions/0002-harness-provider-client-vendor.md): shared names for harnesses, providers, clients, and vendors.
- [`0003-trail-is-the-session-record.md`](decisions/0003-trail-is-the-session-record.md): one trail per session as the shared record format.
- [`0004-words-for-people-hosts-and-the-relay.md`](decisions/0004-words-for-people-hosts-and-the-relay.md): vocabulary for people, hosts, and Cloud Relay.

See all decision records in [`decisions/`](decisions/).

## Pin and check a product repository

Start with a product repository and a sibling clone at `../vapor-spec`. Choose a trusted commit on the spec repository’s main branch. Use a checkout without local edits and keep it at that commit throughout these steps.

1. From the vapor-spec root, check the committed index.

   ```sh
   cumulus spec build --check
   ```

2. From the product root, copy the index into `.spec/index.json` and write `.spec/lock.json`. This replaces both files. The lock records the supplied commit, UTC date, and SHA-256 of the index. `sync` checks the commit format without looking it up in Git.

   ```sh
   cumulus spec sync ../vapor-spec/index.json --commit "$(git -C ../vapor-spec rev-parse HEAD)"
   ```

3. For a first pin, create `.spec/repo.json` with your [components](components.json). A repository that implements only `core` can start with the following file. [The format reference](FORMAT.md#specrepojson) covers scan patterns, exceptions, and evidence pointers.

   ```json
   {"components":["core"]}
   ```

4. Record the starting counts of retired names and the verified statements. In a Git worktree, the ledger uses tracked files. The check also scans untracked files that Git does not ignore. Add new implementation and test files to Git first.

   ```sh
   cumulus spec ledger --init
   ```

5. Compare the product copy with the index at the commit named in the lock. Run this from the product root with the commit available in the sibling clone.

   ```sh
   cumulus spec check --verify-pin ../vapor-spec
   ```

6. Review and commit the four `.spec` files.

A local checksum can match an index copied from the wrong commit. `--verify-pin` compares the local index with the bytes at the named commit without running code from that checkout. For a pull request, add `--diff-base origin/main` or use the actual base revision.

### Run the pinned Python checker

The [vapor-spec action](action.yml) runs the Python checker from the commit named in the product lock. Use it when CI needs the checker and index from the same revision.

1. Run the local check from the product root. Replace `origin/main` with the pull request base when it differs.

   ```sh
   VAPOR_SPEC_DIR=../vapor-spec sh ../vapor-spec/tool/ci-check.sh origin/main
   ```

2. To add the check to GitHub Actions, print the step below and place its output after checkout in your required job.

   ```sh
   printf '%s\n' "- uses: vaportown/vapor-spec@$(git -C ../vapor-spec rev-parse HEAD)"
   ```

<!-- claim[ci.pin] -->
The action fetches the commit named in `.spec/lock.json`, compares its index with the product copy, and runs that commit’s tool. Review changes to the lock because a new pin can change the tool. The local command reads the same files from the sibling clone.

<!-- watch[ci.pin] -->
To keep gains in a product repository, set `require-ledger: 'true'` under `with` on the action. For the local command, set `VAPOR_SPEC_REQUIRE_LEDGER=true`. Both checks leave the product files untouched.

<!-- watch[ci.pin] -->
The check fails on an unrecorded lower name count or a newly verified statement. Stage the source and test files, run `cumulus spec ledger --tighten`, and review `.spec/ledger.json`. With a base, removing a verified statement from the ledger also fails. These checks track citations and evidence references. Run the tests they name separately.

### Fix a broken citation

Cite a rule with `spec[impl naming.rename.thorough]` on its implementation or `spec[verify naming.rename.thorough]` on its test. Use `spec[ref naming.rename.thorough]` for a mention.

For example, `spec[ref trail.identity.one-per-session+2]` requests version 2. When the pin holds version 1, `check` reports the file and line and exits 1. After comparing the code with the pinned rule, use `spec[ref trail.identity.one-per-session]` for version 1. Rerun `check` to confirm the correction.

```sh
cumulus spec check
```

### Read a product check

[The product checks](FORMAT.md#commands) cover the pin, citations, retired names, evidence, and configuration. `--diff-base REF` also catches increases to recorded counts and a changed index digest under the same commit. The report calls out changes to the pin, scan scope, exceptions, and verified statements.

The report flags accepted statements in scope without implementation markers and lists refused synonyms in use. When either group has more than three entries, the text report shows a count and three examples. Use `check --all` to expand both groups.

To locate a retired name, run `uses`. It lists files by count, largest first. To see each occurrence of `account`, use the second command.

```sh
cumulus spec uses
cumulus spec uses account --lines
```

<!-- claim[cli.report] -->
`check --json` prints one object with `ok`, `exit`, `mode`, `errors`, and `report`. Each error includes `file`, `line`, `message`, `fix`, and `malformed`. When available, `detail` gives more context and `gate` identifies the failed check. A report with `mode` set to `product` also includes `summary` with `pinned`, `files`, and `names`.

### Roll up coverage across repositories

<!-- claim[cli.rollup] -->
From the vapor-spec root, pass one or more pinned product checkouts to `rollup` to aggregate statement states across the suite. Outside the spec repository, pass `--spec-root` or omit it to compare against the first product's pinned index.

Add new files that cite rules to Git before running `rollup`. In a Git worktree, it reads markers from tracked files only.

```sh
cumulus spec rollup --critical --require-verified ../vapor-mac ../vapor-trail
```

`rollup` reports pin drift when a repository pins a different commit or index digest, breaks down `verified`, `implemented`, `missing`, and `unpinned` counts by component, and lists unverified `critical: yes` statements. Filter the scope with `--critical`, `--accepted`, or `--component COMP`. `--json` prints one sorted object with `repositories`, `pin_alignment`, `totals`, `components`, `statements`, and `unverified_critical`. `--require-verified` exits 1 when any selected statement is not verified in a component declared by the supplied repositories.

## How a rename works

1. The owner rules on a new name. The glossary entry gains `- was: oldname`, and its `kept` field names any sense in which the old word stays correct.
2. Run `build` and replace unquoted uses that it reports in terms and statements. Ignore patterns and exempt fields are listed in [the term format](FORMAT.md#terms). Commit the new `index.json`.
3. Sync the new index in each product repository. If the scan finds a retired name with no recorded count, run `ledger --init` to record its starting count.
4. Run `ledger --tighten` after renaming uses to lower the stored count. Each exception in `.spec/repo.json` needs a reason. For a sense that applies everywhere, put an `ignore` pattern on the term.
5. The rename is finished in a repository when the count is zero.

The name check splits identifiers into words, so `AccountRecord`, `account_id`, `ACCOUNT_ID`, `account-id`, and `/v1/accounts` each count once for `account`. It skips `accountant`, `accounting`, `multitask`, and `subtasks`. Both `MultiTask` and `sub_tasks` count for `task`.

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | The command succeeded. Reports can include suggestions |
| 1 | A rule failed. In `check`, examples include an unknown component or an exception without a reason |
| 2 | Invalid command arguments, malformed input, or an internal error |

File errors include a location and a suggested fix. Invalid command options print usage on standard error.

## Change the specification

After editing `glossary.md`, a behaviour file, or a decision record, build and check the index.

```sh
cumulus spec build
cumulus spec check
```

Commit `index.json` with the change. If a statement changes meaning, raise the version in its marker. For a wording change alone, use `build --editorial` to record the previous text hash. [`FORMAT.md`](FORMAT.md) gives the rules for IDs and versions.

## Verification & architecture

[Compare the Rust and Python commands](scripts/check-native-spec.sh) from this checkout. The script tests a product in a temporary directory and rejects a changed index even when its local checksum matches.

```sh
bash scripts/check-native-spec.sh
```

<!-- claim[cli.show.trail] -->
With Python 3.9 or later, run the same lookup from the vapor-spec root using only the Python standard library.

```sh
python3 tool/vapor_spec show trail.identity.one-per-session
```

The Python checker lives in `tool/vapor_spec/`. `python3 tool/vapor_spec` and `python3 -m vapor_spec` (with `tool/` on `PYTHONPATH`) run the same command line. The test suite exercises both entry points.

```sh
python3 -m unittest discover -s tests
```

Package the CLI for a machine with Python. The same source produces the same `dist/vapor-spec.pyz` bytes.

```sh
python3 tool/package.py
```

[Cumulus](https://github.com/vaportown/cumulus) connects the CLI examples to their [sources](cumulus.json). Run `cumulus affected --since origin/main --summary` after changing the index or tool. Use `cumulus test` to replay [sample edits](cumulus.tests.json) and compare the claims they affect.

## Limits

The tool checks names and citations in text. It cannot tell whether a term has the intended meaning or whether a test catches a broken behaviour. Run the tests separately to verify behaviour.

Run `cumulus spec status --proposed` to list the terms and statements awaiting a decision.

## Vapor links

- [vapor.town](https://vapor.town): the home of Vapor
- [vapor.town/docs](https://vapor.town/docs): how to install and use Vapor
- [`vaportown/vapor`](https://github.com/vaportown/vapor): one terminal screen in Rex for Claude Code, Codex, and Antigravity, free and source-available
- [`vaportown/vapor-mac`](https://github.com/vaportown/vapor-mac): the macOS app, which is paused
- [vapor.town/browser](https://vapor.town/browser) · [`vaportown/vapor-browser`](https://github.com/vaportown/vapor-browser): isolated WebKit profiles for coding agents
- [`vaportown/vapor-trail`](https://github.com/vaportown/vapor-trail): local transcript pricing and quota runway

## License

vapor-spec is released under the [MIT License](LICENSE).
