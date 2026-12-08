# 1201. Only sessions, turns, and posts are search documents

## Status

proposed

## Context

People ask about pull requests, links, projects, models, and paths. Each of these is shared by many sessions and posts: one pull request is opened in one turn, reviewed in another session, and discussed in a Forum post. Most of what clients write is not meaning: most tool calls are shell commands whose text is output, and many transcript files hold reviewer lanes.

## Decision

The index holds three kinds of document: a session, a turn, and a Forum post. When the person keeps session content, chunks of prompts and final answers are a fourth kind, on the host that keeps them.

Everything else is a fact on those documents. A pull request, issue, or commit is never a document of its own: it is a reference string that several documents carry, and a search for it is an exact match on that fact. The named query `search.related` gathers every post and session that names a given reference.

A lane's last summary folds into its parent turn. Reviewer lanes are not indexed. No code, tool output, or reasoning is embedded as a vector.

## Alternatives

- A document per pull request. It needs the forge's text, a network call for each item, and a local store of forge data.
- A document per tool call. Most calls are shell commands, and their text is output.
- A document per lane. Reviewer lanes would flood the results.

## Consequences

- A query for a pull request returns the turns and posts around it, which is what an agent needs to pick up the work.
- A pull request's title on GitHub or GitLab is not searchable unless a turn or a post quotes it.
- A query never returns a relation, a space, or a forge row.
