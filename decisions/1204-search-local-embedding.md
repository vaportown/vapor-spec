# 1204. Vectors come from a small embedding model in the app's helper

## Status

proposed

## Context

Search by meaning finds a turn when the query shares no word with it, and it needs a vector for each document. Embedding should run on the person's own devices, while summaries come from a harness model, not a local language model (decision 0912). None of the person's provider logins includes an embedding endpoint. Vapor.app already runs a machine-learning helper process with a socket, and decision 0912 keeps that process while removing local model settings from the interface.

## Decision

Vectors come from a small open embedding model, text part only, run in the existing helper process and never inside `vapord`. Each vector is cut to 256 dimensions and stored as 256 int8 values plus a 256-bit sign signature. A query scans the signatures by Hamming distance, then rescores the best candidates with the int8 vectors. There is no vector extension, no approximate graph index, and no vendor API.

The helper loads the model only while it embeds and unloads it after five idle minutes. Settings show semantic search as on or off with its download size, never a model choice. The model is switched on by default only if it passes the bar of decision 1209.

## Alternatives

- A vendor embedding API. It needs a new paid key, sends every summary off the host, and stops when the host is offline.
- A larger open embedding model. It needs far more memory, for little gain on short summaries.
- Static embeddings in the daemon. Retrieval is weaker, and they add tens of MB the daemon cannot take.
- The sqlite-vec extension. Apple's system SQLite does not load extensions.
- An HNSW graph index. It is approximate and heavier, and no person's past sessions reach the ten million documents where it pays off.

## Consequences

- Vectors exist only on a Mac where the app runs.
- A headless host searches with words and facts, reports that it has no vectors, and returns no error.
- Rows synced from a headless host get vectors on any Mac that indexes them, and results merge by rank.
- A Linux helper waits until the evaluation shows that vectors earn their place.
