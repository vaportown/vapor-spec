# 1205. Three retrievers are joined by reciprocal rank fusion

## Status

proposed

## Context

Every query runs three retrievers: word search, an exact match on facts such as a pull request or a path, and vector search. Their scores sit on different scales: a BM25 score, a match or no match, and a cosine similarity. BM25 scores also differ between devices, because each device's index holds different documents.

## Decision

Reciprocal rank fusion with `k = 60` joins the three ranked lists. It uses each document's rank in each list, never the raw score. Three priors then multiply the fused score: a kept decision post by 1.4, a document in the caller's own project by 1.2, and a recent document by up to 1.15, fading over about a month.

Every parameter lives in one versioned table, `ranking.v1`, so a change to ranking is a reviewed change with an evaluation result. The evaluation also tries a tuned weighted sum of normalized scores, and Vapor adopts it only if it wins on the held-out questions.

## Alternatives

- A tuned weighted sum from the start. It needs labelled examples that the system does not have yet.
- A learned ranker. It needs far more labelled examples.

## Consequences

- Ranks, not scores, cross hosts. When a search reaches the person's other devices, their lists merge by the same fusion over each device's ranks, deduplicated by document id.
- Today's kept-decision boost of 1.4 carries over unchanged.
