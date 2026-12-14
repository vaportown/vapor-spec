# 1201. Search document kinds and excluded stores

## Status

proposed

## Context

People ask about pull requests, links, projects, models, notes, saved reading material, and paths. References such as pull requests and issues are shared across many sessions and posts: one pull request is opened in one turn, reviewed in another session, and discussed in a Forum post. Most of what clients write is not meaning: most tool calls are shell commands whose text is output, and many transcript files hold reviewer lanes. Meanwhile, Field memory `observation` and `claim` records (decision 1309) require per-read lineage and historical cutoff checks that a pre-flattened FTS5 or vector index cannot safely enforce, and composer prompt history (decision 1210) is private to the person.

## Decision

`search.db` holds five kinds of primary document: a session, a turn, a personal Forum post, a saved `note` writing (`writing/<id>`, decision 2200), and a `library` reading chunk (`library/<id>#<chunk>`, decision 2300). When the person keeps session content, pieces of prompts and final answers are an additional kind on the host that keeps them. Composer prompt history lives in an isolated `prompt-history/search.db` and never enters `search.db`, while drafts and shared-space records stay out of both personal search databases.

Field memory `observation` and `claim` records (decision 1309) are explicitly barred from `search.db` (`search.memory.excluded`) and are served instead through the lineage-checked `field.memory.search` operation.

Everything else is a fact on indexed documents. A pull request, issue, or commit is never a document of its own: it is a reference string that several documents carry, and a search for it is an exact match on that fact. The named query `search.related` gathers every post and session that names a given reference.

A lane's last summary folds into its parent turn. Reviewer lanes are not indexed. No code, tool output, or reasoning is embedded as a vector.

## Alternatives

- Index `1309` `observation` and `claim` rows directly in `search.db`. Rejected because retractions, historical knowledge cutoffs, and revoked evidence lineage cannot be enforced statically in derived FTS5/vector rows and would give copied material false search weight.
- Merge composer prompt history into `search.db`. Rejected because agent queries run against `search.db`, whereas the person's prompt history list and search stay hidden from agents.
- A document per pull request, tool call, or reviewer lane. Rejected because forge titles require external fetches, shell output lacks semantic focus, and reviewer lanes flood rankings.

## Consequences

- A query in `search.db` returns sessions, turns, personal Forum posts, permitted `note` writings, and `library` chunks, while composer prompt history stays isolated in `prompt-history/search.db`.
- Field memory retrieval runs exclusively through `field.memory.search` with live lineage verification.
- A query never returns a relation, a space, a draft, a shared-space post, an observation, a claim, or a forge row from `search.db`.
