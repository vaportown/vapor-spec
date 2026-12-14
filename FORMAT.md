# File format

`cumulus spec` reads Markdown entries and JSON configuration. A malformed entry or duplicate ID produces a diagnostic with a file, line, and suggested fix.

## Files in this repository

| Path | Holds |
| --- | --- |
| `glossary.md` | Terms: one entry per concept name |
| `behaviour/*.md` | Statements: one entry per required behaviour |
| `decisions/NNNN-slug.md` | Decision records: why a statement or term reads as it does |
| `components.json` | Components and the repositories that implement them |
| `index.json` | Built from the files above by `cumulus spec build`. Committed |
| `platforms.json` | Features, targets, and evidence for `cumulus spec platforms` |
| `platforms.lock.json` | SHA-256 fingerprints of verified immutable records in `platforms.json` |

## Files in a product repository

| Path | Holds |
| --- | --- |
| `.spec/index.json` | A copy of this repository's `index.json` at one commit |
| `.spec/lock.json` | `commit` (40 or 64 lowercase hex digits for `sync`), `date` (UTC), and `sha256` (hex digest of the index bytes) |
| `.spec/repo.json` | The repository's components, scan rules, exceptions, and evidence pointers |
| `.spec/ledger.json` | Counts that may only fall, and the statements that reached verified |

## Entries

An entry starts with a marker alone on a line, at column 0. Its body is the text up to the first bullet. Its fields are the bullets that follow, each `- key: value` on one line. The entry ends at the next marker, the next heading, or the end of the file. Blank lines may sit between fields; any other line after the first field is an error. Text outside entries is commentary and the tool ignores it, with two exceptions that are errors: a line that starts like a marker but is not one at column 0 (`  spec[`, `spec [`, `Spec[`), and a `- key: value` bullet whose key is a field of the file's entries. A fenced code block (three or more backticks or tildes) outside an entry is commentary, so examples of the syntax can sit in one.

Files are UTF-8. A leading byte order mark is dropped; a byte that is not UTF-8 is an error with its line.

### Terms

The [harness entry](glossary.md) begins with these fields. The full entry also includes ignore patterns and notes.

```markdown
term[harness]
One AI subscription profile set up on a host. Two Codex logins on one host are two Codex harnesses, and they are not exactly interchangeable.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- was: account
- kept: "Account" stays correct for the vapor.town account and for accounts outside Vapor, such as a GitHub, Stripe, or Apple account. The sign-in at a provider is a "provider login".
- never: seat, subscription
```

The word inside the brackets is the canonical name. It may hold spaces (`term[needs you]`) and dots inside a word (`term[vapor.town account]`). Names are unique without regard to case or to the difference between a space and a hyphen, so `term[needs you]` and `term[needs-you]` are the same name. A retired name belongs to one term and is never the name of a current term.

| Key | Count | Value |
| --- | --- | --- |
| `status` | 1 | `ruled` when the owner chose the name, `proposed` when an agent did and the owner has not ruled |
| `since` | 1 | Date the name took effect, `YYYY-MM-DD` |
| `source` | 1 | `owner YYYY-MM-DD`, or `decisions/NNNN-slug.md` |
| `was` | 0 or more | One retired name this term replaces. The name check counts it |
| `kept` | 0 or 1 | Senses in which a retired name stays correct. Prose for people and agents |
| `never` | 0 or 1 | Comma-separated synonyms to refuse. Reported, never gated |
| `ignore` | 0 or more | A regular expression, searched in each line. A use of one of this term's retired names that lies inside a match is not counted; other uses on the same line still count |
| `note` | 0 or more | Prose |

A retired name is one lowercase word. The check splits identifiers and counts whole words, including plurals. `AccountRecord`, `account_id`, and `accounts` each contain `account`. The scan also checks file and directory names such as `tasks.rs` and `AccountsView/`, reporting path matches at line 0. Only `ruled` terms contribute retired names to the count.

In the specification, `build` checks term names, statement IDs, entry text, and fields other than `was`, `kept`, `note`, and `ignore`. Double quotes exempt text in bodies and fields. A term’s `ignore` patterns exempt matching uses of its retired names, including in statement IDs.

### Statements

```markdown
spec[mission.fuel.stop]
While a session runs in a mission, when a turn crosses the mission's fuel budget, the session MUST stop.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
- critical: yes
```

| Key | Count | Value |
| --- | --- | --- |
| `status` | 1 | `accepted` (the owner stated or approved it), `proposed` (an agent's design choice awaiting the owner), or `retired` |
| `source` | 1 | `owner YYYY-MM-DD`, or `decisions/NNNN-slug.md` |
| `applies` | 1 | Comma-separated component names from `components.json` |
| `evidence` | 1 | Comma-separated kinds from `test`, `model`, `proof`, `journey`, `budget`, or the single word `none` |
| `critical` | 0 or 1 | `yes` |
| `was` | 0 or more | A former id of this statement |
| `replaced-by` | 0 or 1 | For `retired`: the id that took over |
| `note` | 0 or more | Prose |

Writing rules:

- One statement holds one idea in one or two sentences. Explanation goes in commentary with no marker.
- Use MUST, MUST NOT, and MAY for what binds. Use the While, When, and If patterns where they fit.
- Name concepts only by glossary terms. Follow the [rules for retired names](#terms).
- Leave out file names, function names, and numbers that live in another artifact.

### Decisions

A decision record is a Markdown file `decisions/NNNN-slug.md` with these headings, in this order: a title (`# NNNN. Title`), `## Status` (`proposed`, `accepted`, or `superseded by NNNN`), `## Context`, `## Decision`, `## Alternatives`, and `## Consequences`. No other `#` or `##` heading appears; deeper headings may.

## Ids

- A statement id is two to four segments joined by dots, most general first: `area.topic.claim`. A segment is lowercase letters and digits, with single hyphens between them. The first segment is a glossary term (in lowercase, spaces written as hyphens) or an area listed in `components.json` under `areas`. No segment names a repository, a product, or a language. The tool checks repository names from `components.json` and a fixed list of programming languages; product names have no list, so that part is for review.
- A change of meaning adds a version to the marker: `spec[mission.fuel.stop+2]`. No suffix means version 1, and a written version is 2 or more. An edit to the text at the same version is an error unless the build is run with `--editorial`, which records a wording-only change by keeping the former text hash in the statement's `editorial` list in `index.json`. Once an `index.json` exists, a statement it does not hold starts at version 1.
- An id is never reused. A retired statement stays in its file with `status: retired`.
- A renamed id keeps `was:` with the old id, and keeps every older former id too. The same version and `--editorial` rules apply after a rename. A marker that cites any former id fails with the current id in the message.

## Markers in product repositories

A marker is the text `spec[verb id]` or `spec[verb id+N]` anywhere on a line: in a comment, a test name, a proof, or a document. One space follows the verb, and no letter of any script, digit, or underscore comes right before `spec[`, so code such as `spec[key]` is never a marker.

| Verb | Meaning |
| --- | --- |
| `impl` | This code implements the statement |
| `verify` | This test, model, or proof checks the statement |
| `ref` | This text mentions the statement |

`status` reports one state per statement for all matching local components. It shows *verified* when a `verify` marker exists and all configured evidence pointers resolve, even without an `impl` marker. Otherwise it shows *implemented* with an `impl` marker or *missing* without one. Use markers at the pinned version.

## `.spec/repo.json`

This example assumes a vlint file that defines the `find-session` journey. Use the components and evidence files in your repository.

```json
{
  "components": ["core", "ui"],
  "scan": {
    "include": ["crates", "docs", "scripts", "specs", "README.md"],
    "exclude": ["CHANGELOG.md"]
  },
  "exceptions": [
    {"name": "account", "path": "crates/vapor-proto/tests/fixtures/v1.json", "reason": "wire v1 is frozen for released hosts"}
  ],
  "evidence": {
    "ui.navigation.compact-detail": [
      {"kind": "journey", "file": "vlint.journeys.json", "key": "find-session"}
    ]
  }
}
```

- `components` lists the components this repository implements.
- `scan.include` and `scan.exclude` accept paths and glob patterns relative to the repository root. `*` and `?` stay within one path segment, `**` spans segments, and a directory match includes its descendants. Omitting `include` selects all paths before exclusions. An empty `include` list selects none.
- The scan skips `.git` and `.spec`. In a Git worktree, `check` reads tracked files and untracked files that Git does not ignore. The ledger reads tracked files only. Without a Git file list, both walk the directory tree.
- The scanner skips the contents of symbolic links, files over 2 MiB, and files with a zero byte in the first 8 KiB. Their names count. JSON reports list every skipped path by reason. Text reports show up to five paths per reason.
- An exception removes one path or glob from the count of one retired name, including names in the path itself. It needs a reason. The report lists exceptions that match no uses.
- An evidence pointer names a `kind` the statement requires and a `file`. For a `.json` file, include a `key` present in an object at any depth. The resolved path must point to a regular file inside the repository.

## `.spec/ledger.json`

For the configuration above, assume a test cites `spec[verify ui.navigation.compact-detail]` and no retired names count.

```json
{
  "names": {"account": 0, "task": 0},
  "verified": ["ui.navigation.compact-detail"]
}
```

- `names` limits each retired name’s count. `check` fails if the count exceeds its entry or a name with a positive count lacks an entry. `ledger --init` records missing entries and leaves recorded counts alone. `ledger --tighten` lowers recorded counts when the scan finds fewer uses.
- With `--diff-base REF`, `check` rejects an increase in a recorded count. For a name already retired at `REF`, an absent entry in that ledger counts as zero.
- `verified` lists statements whose verification the check protects. Both ledger modes add verified statements in scope. A listed statement that loses its `verify` marker or a configured evidence file fails the check. `check --diff-base REF` reports removals from the list for review.

## Commands

[Install Cumulus](README.md#look-up-a-term-or-a-statement) 0.15 or later to run these commands. Add `--json` to any command for machine-readable output.

The [pinned Python checker](README.md#run-the-pinned-python-checker) uses the product’s locked revision.

If a Python diagnostic suggests `vapor-spec find` for a missing ID, use `cumulus spec find` with words from the rule.

| Command | Run in | Does |
| --- | --- | --- |
| `cumulus spec build [--check] [--editorial]` | This repository | Writes `index.json`. With `--check`, compares the file with a fresh build and reports totals on success without writing it |
| `cumulus spec check [--diff-base REF] [--verify-pin DIR] [--all \| --summary]` | Either | Checks entries and the index here. In a product repository, runs the checks below. Only products accept `--verify-pin` |
| `cumulus spec terms` | Either | Lists terms with their retired names and refused synonyms |
| `cumulus spec show ID_OR_TERM` | Either | Prints a term or statement. Resolves retired names and former IDs |
| `cumulus spec find WORDS...` | Either | Returns terms and statements matching all search words, ignoring case |
| `cumulus spec status [--proposed]` | Either | Lists statements and their components here. In products, lists local states and verification locations. `--proposed` selects proposed terms and statements |
| `cumulus spec sync INDEX_JSON --commit SHA` | Product root | Copies the index into `.spec/` and writes the lock without looking up the commit |
| `cumulus spec platforms [--table \| --check] [--feature ID] [--platform ID]` | This repository | Prints the inventory as a Markdown table by default. `--check` validates the inventory and prints totals |
| `cumulus spec uses [NAME] [--lines]` | Product repository | Lists counted uses by file, largest count first. `--lines` prints the location and identifier for each use |
| `cumulus spec ledger (--init \| --tighten)` | Product repository | Records missing names or lowers recorded counts. Both modes add verified statements in scope |
| `cumulus spec rollup [--spec-root DIR] [--critical] [--accepted] [--component NAME] [--require-verified] REPO [REPO ...]` | Either | Aggregates statement coverage and pin alignment across product repositories. In Git worktrees, only tracked files contribute markers. `--require-verified` exits 1 when a selected statement lacks verification in a declared component |

In a product, a lock digest mismatch makes `ledger` and the default `status` exit 2. `status --proposed` reads the index without comparing its digest.

Use `cumulus spec check --verify-pin DIR` in the product to compare its index with the locked commit in a trusted local clone of vapor-spec at `DIR`. The default check compares the local index with the digest in the lock.

### Product errors

1. The copied index differs from the lock digest or the form `build` writes. With `--diff-base REF`, changing the index digest under the same commit also fails.
2. A recognized marker has an invalid ID or version, cites a missing, retired, or renamed statement, or requests a version newer than the pin.
3. A marker requests a version older than the pin.
4. A retired name exceeds the ledger. `--diff-base REF` identifies added lines that contribute to the excess and reports increases in recorded counts.
5. An evidence pointer fails to resolve.
6. A statement in the ledger loses verification.
7. A configuration or ledger entry violates its rules, for example an unknown key, unknown component, or missing exception reason.

### Product reports

`check` reports accepted statements in scope without `impl` and implemented statements in scope without `verify`. It flags implementations of proposals, new verifications, and missing pointers on verified statements for required kinds other than `test` and `none`. Other reports cover refused synonyms, counts below the ledger, skipped files, and unused exceptions.

For groups of more than three accepted statements without implementations or more than three refused synonyms, text output shows the count and three examples. `check --all` expands those groups. `check --json` includes each report item.

`cumulus spec check --summary` counts advisory items and keeps each error and fix. With `--json`, it returns `reportCounts` in place of `report`. Choose either `--summary` or `--all`.

The text summary gives the first 12 hex digits of both the pinned commit and the index SHA-256. It lists the file count, retired name counts, ledger limits, and nonzero exception counts. The JSON summary includes full hashes. An input error can stop the check before a summary is available.

### Compare with a base

In this repository, `check --diff-base REF` checks statements against the index at `REF`. It reports wording edits at the same version and changes to `status`, `applies`, `evidence`, or `critical`.

In a product repository, the comparison reports pin changes when the index digest changes. It also flags removed components or verifications, added exclusions, new include limits, dropped include patterns, and new exception name and path pairs. For the first pin it lists include limits, exclusions, and exceptions.

## Pin and exception policy

The [pin proposal](decisions/0802-pin-a-release-and-check-every-change.md) describes two rules awaiting a decision alongside one retired proposal.

- `spec.pin.present` and `spec.pin.commit-tool` require each product repository to carry `.spec/index.json` and `.spec/lock.json` (`commit`, `date`, and `sha256`) and run the CI check from that exact spec commit.
- `naming.rename.exception-home` is retired so scan rules and exceptions stay in each product repository rather than moving into `vapor-spec`.

Record exceptions in `.spec/repo.json` with a reason. Use `check --diff-base REF` to review new exception name and path pairs.
