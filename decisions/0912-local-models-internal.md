# 0912. Local models leave the settings and use on-demand workers

## Status

proposed

## Context

The Mac app's settings previously listed on-device models with download buttons for session naming and routing grading, backed by an always-running Python `ml.sock` helper process. Summaries and titles need accuracy that small local models do not give reliably, an always-resident Python socket wastes memory and adds cold-probe timeouts to helper and judge paths, and interactive session starts cannot afford multi-second LLM grading latency. Dictation and optional local search embeddings (decision 1204) still use on-device inference when invoked.

## Decision

The local model list leaves the settings across surfaces. Diagnostic views stay behind an internal flag. [Decision 0916](0916-local-summary-backup.md) allows Settings to explain the local summary backup. The model list and downloads stay hidden.

The always-running `ml.sock` helper process is retired (`settings.local-models.helper-kept` retired): dictation and optional local embedding work start an on-demand local worker with an idle timeout instead of keeping a persistent socket open, and judge or helper paths never probe `ml.sock`.

The session namer drops its local model step; titles come from chapter-title helper calls (decision 0915) with sanitized fallback titles. Interactive session launches default to deterministic sub-millisecond zero-I/O grading (decision 0405), reserving metered pooled helper-call grading strictly for opted-in ambiguous background mission dispatches.

## Alternatives

- Keep `ml.sock` always running. Wastes resident memory when dictation is idle and stalls judge paths on cold socket probes.
- Run a metered helper call on every interactive session start. Adds multi-second startup latency and background fuel overhead to every prompt.

## Consequences

- A new person never downloads a local title or icon model, and dictation continues to work through an on-demand worker.
- Interactive session starts grade in under 1 millisecond with zero I/O, while opted-in background mission LLM grading meters its fuel to that mission.
- Decision 0401 remains superseded.
