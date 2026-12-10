# 1210. Find an earlier prompt while writing a new one

## Status

proposed

## Context

People remember a fragment of an earlier request, the project they worked on, or roughly when they sent it. They also remember decisions described in chapter summaries. Opening a different session to search can interrupt a long draft or a recording.

## Decision

A fresh composer shows recent submitted prompts below the editor. Each row gives the project, submission time and enough of the request to recognize it. A separate search field looks through available prompts, turn summaries and chapter summaries. Results identify the type and open at the matching passage. Project and calendar controls combine with the query. Clearing the search restores the recent list with the chosen filters.

Draft text, the history query and the selected result have separate lifetimes. Browsing or previewing a match preserves the draft and the transcription. Reusing text requires an explicit edit that the person can undo. An empty history distinguishes a host with no submissions from one that is unavailable.

Previously dispatched prompts that the app already holds can appear on that device. Importing native prompts for search takes an explicit choice of host, sources and start time. An import for prompt history authorizes only the person's messages. It does not turn on full transcript retention or model training. Keep content-class documents and their vectors on the originating device. Use the existing derived-text setting for turn and chapter summaries. Honor exclusions, secret scrubbing, and removal of absolute host paths and URL query strings before storing excerpts or vectors.

The origin host owns each source reference. Replaying an import updates the same document. Revoking access immediately hides the affected results, even if the source is offline. A verified exclusion or deletion removes its text, chunks and vectors. A temporarily inaccessible source keeps its prior state and the import reports the gap. Retrying can restore coverage after the source returns.

The same local model encodes documents and queries. Its identity includes the weight revision, tokenizer, query and document formatting, output dimensions and quantization. Build a replacement index alongside the current one and switch only after qualifying it. A host with missing weights can still find exact words, identifiers and project names. Evaluate paraphrases, misspellings and literal identifiers separately, including short and long prompts. Report corpus and sample counts, rank quality, warm query time, indexing speed, memory and storage.

## Alternatives

A search box bound directly to the draft makes every search an edit. Copying full assistant responses to support history increases retention and can drown out the person's original request.

## Consequences

Recent history remains useful before embeddings are installed. A portable test fixture can compare devices. A private evaluation can use the person's history and emit aggregate numbers.
