# 1203. Word search uses SQLite FTS5

## Status

proposed

## Context

The daemon, `vapord`, has no room left in its binary size budget. It already links SQLite, and SQLite's FTS5 full-text module is compiled into both the system SQLite on Apple platforms and the bundled build on Linux. Search also needs exact matches on identifiers such as paths, symbols, and error codes, which often appear inside longer words.

## Decision

Lexical search uses two FTS5 tables in `search.db`. The first uses a word tokenizer over the title, the text, and the identifiers, ranked by BM25 with the title weighted 4, the identifiers 3, and the text 1. The second uses the trigram tokenizer over the identifiers only, so `source_path` or `ERR_STRIPE_SIG` matches inside a longer string without a word boundary.

Fact filters and the full-text match run in one SQL statement, in one transaction.

## Alternatives

- Tantivy. It ranks very common terms faster, and it adds about 3 to 6 MiB of code, a second storage engine, and no join with facts.
- A trigram index over all text. It is about three times the size of the text, for prose that words already match.
- A hand-written inverted index. It would rebuild what FTS5 already provides.

## Consequences

- Indexing adds about 150 to 250 KiB to `vapord`, and the size budget is raised by the measured growth.
- At a million documents, a query on a common term may need a fact filter or a time window to stay within its 50 ms budget. If that is not enough, Tantivy in a separate process is the fallback.
