# 1209. Search must beat grep in an evaluation before it becomes the default

## Status

proposed

## Context

The owner asked for strong proof that Vapor's search does better than grep. Published results lean toward grep for conversational memory: a filesystem agent with grep beat a dedicated memory system on LoCoMo, and grep often beat vector retrieval inside coding clients. Labelling real sessions by hand would mean reading private transcripts.

## Decision

The evaluation has four parts.

- A synthetic corpus, committed to the repository: about 2,000 sessions in each client's native format, with planted facts such as an error fixed by a later pull request, a decision recorded as a post, and near-duplicate sessions. Each plant records its correct answer.
- Retrieval measures on that corpus run in CI on every pull request that touches search, ranking, the fact extractor, or the committed summaries. They call no model and start no client. A drop of more than 0.02 in mean reciprocal rank or in any family's recall fails the check.
- A command a person runs over their own sessions builds questions from facts and prints only numbers.
- An end-to-end run, started by a person under a fuel cap the owner approves, gives an agent on a medium-tier model one tool per arm and scores its final answer.

Search becomes the default only when it beats grep over the raw transcripts and grep over the text tree (decision 1208) by at least 0.10 in mean reciprocal rank at 10 and 10 points of recall at 10, and agents using it succeed as often with at least 30% fewer tokens. Vectors are switched on only if they add at least 0.03 overall, and 0.05 on questions that share no word with their answer.

## Alternatives

- Label a sample of real sessions by hand. It reads private transcripts and does not scale.
- Use LongMemEval or LoCoMo alone. They test conversational chat, not coding sessions with pull requests and errors.
- Measure retrieval only. It misses what agents do with the results.

## Consequences

- Search can ship with words and facts only if vectors do not earn their place, and then no model is downloaded.
- A summarizer change is tested for search through regenerated corpus summaries in a reviewed pull request.
