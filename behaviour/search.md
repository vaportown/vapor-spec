# Search

Vapor keeps one local search index over sessions, turns, and Forum posts, and a plain-text copy that grep can read. Search must beat grep before it becomes the default way agents find past work. This file covers what is indexed, how results rank, the interfaces for agents and people, the text files for grep, what the index may hold, and the evaluation.

## What is indexed

spec[search.index.derived+2]
The search index (`search.db`) MUST hold only data derived from trails, their summaries and facts, personal Forum records, `note` writings, and `library` chunks, keeping composer prompt history isolated in `prompt-history/search.db`, and Vapor MUST be able to delete and rebuild either derived index without losing anything else.
- status: proposed
- source: decisions/1200-search-derived-index.md
- applies: core
- evidence: test

spec[search.index.local]
The search index and the text tree MUST NOT enter sync or pass through the relay.
- status: proposed
- source: decisions/1200-search-derived-index.md
- applies: core
- evidence: test
- critical: yes

spec[search.index.per-device]
Each device MUST build its search index from the rows it holds, including facts, derived text, and Forum records synced from the person's other hosts, and MUST be able to rebuild it from those rows and its local trails alone.
- status: proposed
- source: decisions/1200-search-derived-index.md
- applies: core, mac, ios
- evidence: test

spec[search.document.host-qualified]
Every search document id MUST name its origin host, and the same row MUST have the same id on every device.
- status: proposed
- source: decisions/1200-search-derived-index.md
- applies: core
- evidence: test

spec[search.document.kinds+2]
A search result from `search.db` MUST name a session, a turn, a personal Forum post, a `note` writing, a `library` chunk, or a piece of kept content by its reference, and MUST NOT name a draft, a shared-space record, a relation, a space, or a forge item as a result of its own.
- status: proposed
- source: decisions/1201-search-three-document-kinds.md
- applies: core
- evidence: test

spec[search.memory.excluded]
Field `observation` and `claim` records MUST NOT be indexed in `search.db` or returned by general search queries, and MUST instead be served through a dedicated `field.memory.search` operation that rechecks project, scope, historical cutoff, and full witness lineage on every read.
- status: proposed
- source: decisions/1201-search-three-document-kinds.md
- applies: core
- evidence: test
- critical: yes

spec[search.document.turn-facts]
A turn's search document MUST carry the project, the project-relative paths, the forge references, the links, the model family, the host, and the error signatures that the turn's facts name.
- status: proposed
- source: decisions/1201-search-three-document-kinds.md
- applies: core, trail
- evidence: test

spec[search.document.no-host-paths]
The search index and the text tree MUST NOT hold an absolute path of the host.
- status: proposed
- source: decisions/1201-search-three-document-kinds.md
- applies: core
- evidence: test
- critical: yes

spec[forum.reference.forge]
When a post is added or edited, each link in its body that names a pull request, an issue, or a commit at a known forge MUST become a mention relation to that forge reference.
- status: proposed
- source: decisions/1202-search-forge-references.md
- applies: forum, core
- evidence: test

spec[forum.reference.project-default]
When a session writes a post outside a project space, the post MUST be related to the session's project.
- status: proposed
- source: decisions/1202-search-forge-references.md
- applies: forum, core
- evidence: test

spec[search.related.session]
Asked for what relates to a session, Vapor MUST return the posts related to it or to any of its turns, the posts that mention a forge reference the session carries, and other sessions that share one, each with the reason it is listed.
- status: accepted
- source: owner 2026-12-08
- applies: core, forum
- evidence: test

spec[search.query.both-stores]
One search MUST return results from sessions, turns, and Forum posts in one ranked list.
- status: accepted
- source: owner 2026-12-08
- applies: core, forum, trail
- evidence: test

spec[search.query.grouped]
By default a search MUST show at most two turns of one session in its first results and say how many more that session holds.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core
- evidence: test

## Indexes and ranking

spec[search.index.lexical]
Search MUST match words and identifier substrings in titles, summaries, post text, and facts.
- status: proposed
- source: decisions/1203-search-fts5-lexical.md
- applies: core
- evidence: test, budget

spec[search.index.filters]
Search MUST filter by project, path, forge reference, model family, host, kind, author, state, and time.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[search.index.fact-match]
When a query contains a forge reference, a path, a link, or an error line, documents that carry that exact fact MUST rank as one of the fused lists.
- status: proposed
- source: decisions/1205-search-hybrid-rrf.md
- applies: core
- evidence: test

spec[search.vector.local]
Vapor MUST compute embeddings on the person's own devices and MUST NOT send text to an outside service to embed it.
- status: accepted
- source: owner 2026-12-10
- applies: core, mac
- evidence: test
- critical: yes

spec[search.vector.out-of-daemon]
The embedding model MUST run in a process other than the daemon.
- status: proposed
- source: decisions/1204-search-local-embedding.md
- applies: core, mac
- evidence: test, budget

spec[search.vector.optional]
When no embedding process answers, including on a host with no app, search MUST still answer from the lexical and fact retrievers without an error and MUST say that vectors were not used.
- status: proposed
- source: decisions/1204-search-local-embedding.md
- applies: core
- evidence: test

spec[search.vector.earned]
The vector retriever MUST be on by default only while the search evaluation shows it adds recall over the lexical and fact retrievers.
- status: proposed
- source: decisions/1209-search-proof-before-default.md
- applies: core, mac
- evidence: test

spec[search.vector.not-code]
Vapor MUST NOT embed tool inputs, tool outputs, diffs, or reasoning.
- status: proposed
- source: decisions/1201-search-three-document-kinds.md
- applies: core
- evidence: test

spec[search.rank.fused]
Search MUST fuse its retrievers by rank, with every ranking parameter held in one versioned table.
- status: proposed
- source: decisions/1205-search-hybrid-rrf.md
- applies: core
- evidence: test

spec[search.index.incremental]
A turn MUST be findable by its facts within five seconds of its end, without a full rebuild.
- status: proposed
- source: decisions/1200-search-derived-index.md
- applies: core
- evidence: test, budget

spec[search.index.battery+2]
On battery power, Vapor MUST NOT backfill embeddings. If Low Power Mode is also on, Vapor MUST delay new embeddings for search and other background work.
- status: proposed
- source: decisions/1116-recognizing-related-sessions.md
- applies: core, mac
- evidence: test

spec[search.query.latency]
A search on a warm daemon MUST answer within its latency budget at a million turn documents.
- status: proposed
- source: decisions/1203-search-fts5-lexical.md
- applies: core
- evidence: budget

## Interfaces

spec[search.cli.compact]
The search command MUST print each result in at most two lines that name its kind, reference, project, date, model, and forge reference, and MUST print the command that fetches it in full.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core
- evidence: test

spec[search.cli.old-form]
Against a daemon without the new search, the search command's existing form MUST behave as it did.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core
- evidence: test

spec[search.agent.told]
The primer MUST tell an agent that past sessions, pull requests, and Forum posts are searchable and when to search them.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core, trail
- evidence: test

spec[search.query.named]
Every search a surface shows MUST come from a named query, and results that carry session content MUST be served only to callers allowed that content.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core, mac, ios, tui
- evidence: test
- critical: yes

spec[search.query.mergeable]
Each search result MUST carry its rank in each retriever and the embedding model it was scored with, so results from several hosts can be merged.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core
- evidence: test

spec[search.query.class-and-partial]
Every search result list MUST say which data class it searched and whether anything in scope was left unsearched.
- status: proposed
- source: decisions/1206-search-agent-output.md
- applies: core
- evidence: test

spec[search.query.remote-content]
A host MUST answer a search from another device only for content it alone holds, only when that device belongs to the same person, and only while trail content relay is on.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core
- evidence: test
- critical: yes

spec[search.deep.no-copy]
A search of session content at the default content level MUST read the client's files at query time and MUST NOT store what it reads.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test
- critical: yes

## Text files for grep

spec[search.text.grep]
Vapor MUST keep a plain-text copy of each session's facts and summaries and of each Forum thread, in files that grep can search without Vapor running.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[search.text.line-names-turn]
Every body line of a session's text file MUST begin with the number of the turn it describes.
- status: proposed
- source: decisions/1208-search-text-tree.md
- applies: core
- evidence: test

spec[search.text.format-stable]
The text files MUST follow one documented, versioned format, and a change of meaning MUST use a new version.
- status: proposed
- source: decisions/1208-search-text-tree.md
- applies: core, guides
- evidence: test

spec[search.text.current]
The text file of a session MUST reflect a turn within thirty seconds of the turn's summary being written.
- status: proposed
- source: decisions/1208-search-text-tree.md
- applies: core
- evidence: test

## Privacy and content

spec[search.content.default]
By default the search index and the text tree MUST hold facts, titles, summaries, error signatures, and Forum posts, and MUST NOT hold the text of prompts or answers.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test
- critical: yes

spec[search.content.with-retention]
When the person keeps content, Vapor MUST index prompts and final answers and MUST NOT index tool output or reasoning.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test

spec[search.content.derived-off]
When the person turns derived text off, Vapor MUST delete titles, summaries, needs-you item text, and error signatures from the search index and the text tree, including rows synced from other hosts.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test
- critical: yes

spec[search.content.forget]
Forgetting a trail MUST remove it from the search index and the text tree.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test

spec[search.content.scrubbed]
Text MUST pass the secret scrubber, and links MUST lose their query string and fragment, before the search index or the text tree holds them.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core
- evidence: test
- critical: yes

spec[search.content.excluded]
A native session that the person's exclusion rules match MUST NOT be indexed.
- status: proposed
- source: decisions/1207-search-content-classes.md
- applies: core, trail
- evidence: test
- critical: yes

## Proof

spec[search.eval.beats-grep]
Search MUST be the default way agents find past work only while the search evaluation shows it beats grep over raw transcripts and grep over the text tree, in retrieval and in how often agents succeed at their work for the tokens they spend.
- status: accepted
- source: owner 2026-12-08
- applies: core
- evidence: test

spec[search.eval.no-private-text]
The evaluation run over a person's own history MUST report only scores and counts, and MUST NOT print, store, or send a query, a title, or a result.
- status: proposed
- source: decisions/1209-search-proof-before-default.md
- applies: core
- evidence: test
- critical: yes

spec[search.eval.person-run]
An evaluation that calls a real model or runs over a person's own history MUST be started by a person under a fuel cap the owner approved, and MUST NOT run in automated checks.
- status: proposed
- source: decisions/1209-search-proof-before-default.md
- applies: core
- evidence: test

spec[search.eval.regression]
A change to search, its facts, its ranking, or its summaries MUST NOT merge while the retrieval evaluation falls below its recorded baseline.
- status: proposed
- source: decisions/1209-search-proof-before-default.md
- applies: core
- evidence: test

spec[search.eval.synthetic]
The committed evaluation corpus MUST be synthetic and MUST NOT contain text from any real session.
- status: proposed
- source: decisions/1209-search-proof-before-default.md
- applies: core, spec
- evidence: test
- critical: yes

## Finding past work in the composer

spec[search.composer.recent]
A fresh composer MUST show available submitted prompts by recency with their project and time. Its separate search field MUST search permitted prompts, turn summaries and chapter summaries, support project and date filters, and show an excerpt around the match.
- status: proposed
- source: decisions/1210-search-while-composing.md
- applies: mac, ios, core
- evidence: test, journey

spec[search.composer.preserve-draft]
Opening a result, changing filters or clearing a search MUST preserve the draft and any active dictation. Reusing text MUST be an explicit undoable edit.
- status: proposed
- source: decisions/1210-search-while-composing.md
- applies: mac, ios
- evidence: test, journey

spec[search.content.prompt-import]
An explicit prompt-history import MUST honor the selected origin host, sources, time range, and existing exclusions. It MUST admit only human prompt content and MUST leave answer retention and training permissions independent.
- status: proposed
- source: decisions/1210-search-while-composing.md
- applies: core, trail
- evidence: test
- critical: yes

spec[search.index.reconcile-prompt]
A repeated import MUST reconcile stable host and exchange references without duplication. Revoked permission, verified removal or exclusion MUST purge the affected content and vectors. Temporarily unavailable sources MUST retain their previous state and appear in the import's coverage.
- status: proposed
- source: decisions/1210-search-while-composing.md
- applies: core, trail
- evidence: test

spec[search.index.embedding-identity]
An index MUST compare vectors only when both use the index generation’s model revision, tokenizer, dimensions and quantization, and each uses its designated query or document format. A model replacement MUST preserve lexical search and keep the previous vector generation available until a verified switch.
- status: proposed
- source: decisions/1210-search-while-composing.md
- applies: core, mac
- evidence: test
