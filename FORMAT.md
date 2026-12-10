# File format

This file defines what the `vapor-spec` tool reads and writes. The tool refuses anything this file does not allow: an unknown key, a malformed entry, or a duplicate id is an error with a file and line, never a skipped entry.

## Files in this repository

| Path | Holds |
| --- | --- |
| `glossary.md` | Terms: one entry per concept name |
| `behaviour/*.md` | Statements: one entry per required behaviour |
| `decisions/NNNN-slug.md` | Decision records: why a statement or term reads as it does |
| `components.json` | Components and the repositories that implement them |
| `index.json` | Built from the files above by `vapor-spec build`. Committed |

## Files in a product repository

| Path | Holds |
| --- | --- |
| `.spec/index.json` | A copy of this repository's `index.json` at one commit |
| `.spec/lock.json` | `commit` (the full spec commit SHA), `date`, and `sha256` (hex digest of the bytes of `.spec/index.json`) |
| `.spec/repo.json` | The repository's components, scan rules, exceptions, and evidence pointers |
| `.spec/ledger.json` | Counts that may only fall, and the statements that reached verified |

## Entries

An entry starts with a marker alone on a line, at column 0. Its body is the text up to the first bullet. Its fields are the bullets that follow, each `- key: value` on one line. The entry ends at the next marker, the next heading, or the end of the file. Blank lines may sit between fields; any other line after the first field is an error. Text outside entries is commentary and the tool ignores it, with two exceptions that are errors: a line that starts like a marker but is not one at column 0 (`  spec[`, `spec [`, `Spec[`), and a `- key: value` bullet whose key is a field of the file's entries. A fenced code block (three or more backticks or tildes) outside an entry is commentary, so examples of the syntax can sit in one.

Files are UTF-8. A leading byte order mark is dropped; a byte that is not UTF-8 is an error with its line.

### Terms

```markdown
term[harness]
One AI subscription profile set up on a machine. Two Codex logins are two Codex harnesses.
- status: ruled
- since: 2026-12-07
- source: owner 2026-12-07
- was: account
- kept: "account" remains correct for the login at the provider and for the vapor.town account.
- never: profile, seat
- ignore: \baccount (email|login)\b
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

A retired name is one lowercase word. The name check splits identifiers into words (`AccountRecord`, `account_id`, and `accounts` each contain `account`), so it counts the word wherever it appears as a whole word of an identifier or of prose. It also counts the names of files and directories (`tasks.rs`, `AccountsView/`), each once, at line 0 of that path. Only `ruled` terms are gated.

In this repository, no term name or statement id holds a retired name of a ruled term, and neither do the text of any term or statement or any field except `was`, `kept`, `note`, and `ignore`, outside quotation marks. A use that lies inside a match of the owning term's `ignore` patterns is not counted here either, so a term name or text may say "vapor.town account" where the harness term keeps that sense. Statement ids are checked without `ignore` patterns.

### Statements

```markdown
spec[mission.fuel.stop]
While a session runs in a mission, when a turn crosses the mission's fuel budget, the session MUST stop.
- status: accepted
- source: owner 2026-12-07
- applies: core
- evidence: test, model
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
- Name concepts only by glossary terms. A retired name inside a statement is an error.
- Leave out file names, function names, and numbers that live in another artifact.

### Decisions

A decision record is a Markdown file `decisions/NNNN-slug.md` with these headings, in this order: a title (`# NNNN. Title`), `## Status` (`proposed`, `accepted`, or `superseded by NNNN`), `## Context`, `## Decision`, `## Alternatives`, and `## Consequences`. No other `#` or `##` heading appears; deeper headings may.

## Ids

- A statement id is two to four segments joined by dots, most general first: `area.topic.claim`. A segment is lowercase letters and digits, with single hyphens between them. The first segment is a glossary term (in lowercase, spaces written as hyphens) or an area listed in `components.json` under `areas`. No segment names a repository, a product, or a language. The tool checks repository names from `components.json` and a fixed list of programming languages; product names have no list, so that part is for review.
- A change of meaning adds a version to the marker: `spec[mission.fuel.stop+2]`. No suffix means version 1, and a written version is 2 or more. An edit to the text at the same version is an error unless the build is run with `--editorial`, which records a wording-only change by keeping the former text hash in the statement's `editorial` list in `index.json`. Once an `index.json` exists, a statement it does not hold starts at version 1.
- An id is never reused. A retired statement stays in its file with `status: retired`.
- A renamed id keeps `was:` with the old id, and keeps every older former id too. A renamed statement answers to the version rules of its former id: its text cannot change at the same version. A marker that cites any former id fails with the current id in the message.

## Markers in product repositories

A marker is the text `spec[verb id]` or `spec[verb id+N]` anywhere on a line: in a comment, a test name, a proof, or a document. One space follows the verb, and no letter of any script, digit, or underscore comes right before `spec[`, so code such as `spec[key]` is never a marker.

| Verb | Meaning |
| --- | --- |
| `impl` | This code implements the statement |
| `verify` | This test, model, or proof checks the statement |
| `ref` | This text mentions the statement |

The tool derives two states for each statement and component, and nobody writes them by hand: *implemented* when the component's repository holds an `impl` marker, and *verified* when it holds a `verify` marker and every evidence pointer for the statement resolves. Only a marker that cites the pinned version counts.

## `.spec/repo.json`

```json
{
  "components": ["core", "tui"],
  "scan": {
    "include": ["crates", "docs", "scripts", "specs", "README.md"],
    "exclude": ["**/fixtures/**", "CHANGELOG.md"]
  },
  "exceptions": [
    {"name": "account", "path": "crates/vapor-proto/tests/fixtures/v1.json", "reason": "wire v1 is frozen for released hosts"}
  ],
  "evidence": {
    "routing.dispatch.latency": [
      {"kind": "budget", "file": "budgets.json", "key": "route_dispatch_us_p99"}
    ]
  }
}
```

- `components` lists the components this repository implements.
- `scan.include` and `scan.exclude` are paths and glob patterns relative to the repository root. `*` and `?` stay within one path segment, `**` spans segments, and a pattern that matches a directory covers everything under it. With no `include`, every file is in scope. The tool always skips `.git`, `.spec`, and build output listed in `.gitignore` when `git` is available. It does not read the contents of symbolic links, files over 2 MiB, or binary files, and the report lists each one it skipped; their names still count.
- An exception removes one path or glob from the count of one retired name, in contents and in file and directory names. It needs a reason. The report lists an exception that matches no use.
- An evidence pointer has a `kind` from the statement's `evidence`, a `file`, and, for a file ending in `.json` only, a `key`. The pointer resolves when the path is a regular file that, after following links, lies inside the repository, and the key is present as an object key at any depth.

## `.spec/ledger.json`

```json
{
  "names": {"account": 1700, "task": 2210},
  "verified": ["session.rotation.no-stale-stop"]
}
```

- `names` holds, for each retired name of a ruled term, the highest count this repository may contain. `check` fails when the current count is higher, or when a retired name with a count above zero has no entry. A lower count passes, and `vapor-spec ledger --tighten` lowers the stored number. `vapor-spec ledger --init` adds an entry at the current count for each retired name the ledger lacks and changes no stored count. Both read only the files `git` tracks, when `git` is available, so the ledger holds what CI sees; `check` also reads untracked files that `.gitignore` does not cover.
- With `--diff-base REF`, `check` fails when a stored count is higher than at `REF`. A name with no entry at `REF` counts as 0 there, unless the spec pinned at `REF` did not retire it yet.
- `verified` lists statements that reached verified here. `--init` and `--tighten` add each statement that is verified now; only a hand edit removes one, and `check --diff-base` lists each removal for review. `check` fails when one of them loses its `verify` marker or an evidence pointer while it stays in the list.

## Commands

| Command | Run in | Does |
| --- | --- | --- |
| `vapor-spec build [--check] [--editorial]` | this repository | Parses every entry and writes `index.json`. `--check` fails when the committed `index.json` differs from a fresh build |
| `vapor-spec check [--diff-base REF] [--all]` | either | In this repository: every format, id, and vocabulary rule, and `index.json` matches a fresh build; `--diff-base` also holds statement text and ids to `index.json` at `REF` and reports each wording-only edit, with the old and new text, and each change to `status`, `applies`, `evidence`, or `critical` since `REF`. In a product repository: the gates below |
| `vapor-spec terms` | either | Lists terms with their retired names |
| `vapor-spec show ID_OR_TERM` | either | Prints one term or statement |
| `vapor-spec find WORDS` | either | Searches terms and statements |
| `vapor-spec status [--proposed]` | either | Lists each statement with its derived state for the local components and where its `verify` markers are. `--proposed` lists what awaits the owner |
| `vapor-spec sync INDEX_JSON --commit SHA` | product repository | Copies a built index into `.spec/` and writes the lock. It does not run `git` |
| `vapor-spec uses [NAME] [--lines]` | product repository | Lists the files that hold counted uses of each retired name, or of `NAME`, with the most uses first. `--lines` lists each use with its line and identifier. Uses under an exception are given as one number |
| `vapor-spec ledger --init` or `--tighten` | product repository | Writes the first ledger, or lowers stored counts to the current ones |

`status` and `ledger` in a product repository stop with exit 2 when gate 1 fails, since they trust the pinned index.

`check` gates in a product repository. Each message names the file, the line, and the fix:

1. `.spec/index.json` does not match the hash in `.spec/lock.json`, or is not in the exact form `vapor-spec build` writes. With `--diff-base`, also when `.spec/index.json` changed since `REF` while the lock names the same spec commit.
2. A marker cites an id that does not exist, is retired, or was renamed.
3. A marker cites a version lower than the pinned statement's version.
4. The count of a retired name is above the ledger. With `--diff-base`, the message lists the occurrences on lines the diff added (line 0 for a new path), and a ledger count that rose since `REF` fails.
5. An evidence pointer does not resolve.
6. A statement in the ledger's `verified` list is no longer verified.
7. `.spec/repo.json` or `.spec/ledger.json` holds an unknown key, an unknown component, or an exception with no reason.

`check` reports and never fails on: accepted statements in scope with no `impl` marker, statements with `impl` and no `verify`, `impl` markers on proposed statements, verified statements with no evidence pointer for a kind other than `test`, refused synonyms, counts that sit below the ledger, skipped files, and exceptions that match no use. When more than three statements lack an `impl` marker, or more than three refused synonyms are in use, the text output gives each group one line with its count and three examples; `check --all` lists every item, and `check --json` always holds every item. With `--diff-base`, it also reports what a new pin changed in the spec (commit, terms, retired names, statements) and, for review, statements that left the `verified` list, new or wider `exclude` patterns, a narrower `include`, components that left, and new exceptions. When `REF` has no `.spec` directory, the change is the first pin: the report says so and lists every `exclude` pattern, every `include` pattern, and every exception.

Every `check` in a product repository ends with a summary: the pinned commit and the first 12 hex digits of its SHA-256, the number of files read, and, for each retired name, the count, the ledger's number, and the uses that exceptions removed.

The tool uses no model, no network, and no database. It reads `git` only for `--diff-base`, to honour `.gitignore`, and to list tracked files.

## Planned changes

This file describes the tool as it runs today. Proposed statements in `behaviour/spec.md` and `behaviour/naming.md` describe a different form, and this file and the tool change to match when the owner accepts them:

- `naming.rename.exception-home`: scan rules and exceptions move out of `.spec/repo.json` into this repository and reach a product repository only inside the built index. Gate 7 then refuses `scan` and `exceptions` keys in `.spec/repo.json`.
- `spec.pin.present` and `spec.pin.release-tool`: the spec pin becomes the built index, a compact glossary, and the tool from one vapor-spec release, and `.spec/lock.json` names the release and a digest for each file. `sync` gains a release option, and CI runs the tool from the release.

Until then, a product repository records its exceptions in `.spec/repo.json` with a reason, and `check --diff-base` lists each new exception for review.
