# 0912. Local models leave the settings and stay internal

## Status

proposed

## Context

The Mac app's settings list on-device models with download buttons, and the session namer and the routing grader can use them. The owner asked to take local models out of the settings and keep them for later optimization, not to rely on them for accuracy. Dictation depends on the app's local model process, and the search index may run its embedding model there (decision 1204).

## Decision

The local model list leaves the Mac and iOS settings. The view stays in the app behind an internal flag and shows only in Diagnostics when the flag is set. The app's local model process and its socket keep starting, for dictation, internal uses, and the search embedding model. Nothing the person sees mentions local models until the owner decides otherwise.

The session namer drops its local model step. Titles come from the helper (decision 0907).

This record also replaces the grader order of decision 0401. The on-device scorer leaves the default order: it stays internal and off. Graders are tried in this order:

1. A helper call, run through the helper runner (decision 0910), which meters it like every other helper call.
2. The keyword classifier, which always answers.

## Alternatives

- Delete the local model process. Dictation depends on it.
- Keep the on-device scorer first in the grader order. Its quality differs by machine, and the owner does not want local models relied on for accuracy.

## Consequences

- A new person never downloads a local title or icon model.
- Every grade except the keyword fallback now costs a short metered helper call. Grading keeps its deadline, and a session start never fails because a grader failed.
- Decision 0401 is superseded by this record.
