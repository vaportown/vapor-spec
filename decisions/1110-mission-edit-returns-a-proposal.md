# 1110. Editing a mission by chat returns a proposal

## Status

proposed

## Context

A person edits missions by chatting with a medium-tier model, so a person can change a schedule or a budget in one sentence instead of a form. Two hazards arise when wiring mission chat edits into the mission actor model (decisions 1506 and 1507): debiting chat helper calls against the target mission's remaining execution fuel budget deadlocks editing whenever a mission has spent its budget (preventing the person from raising the budget by chat) or fails accounting when a mission has no fuel budget, and mutating a running mission's live state directly mid-step bypasses definition-version locking.

## Decision

Each chat message is one tool-free helper call at the medium tier (decision 0908). The model receives the mission's current definition, its schema, and the recent chat messages, has no tools, and returns a short summary and a guarded definition patch (`program_patch` / RFC 6902 `test` operations against the expected definition version). Vapor dry-runs the patch against a copy of the pinned definition (decision 1506), validates the resulting definition, and shows the person a field-by-field diff with the call's fuel. Accepting commits a person-locked definition update (`1506` definition-version locking and `1507` person-stamped `program_patch`) queued as a control entry rather than mutating running mission state mid-step; if the definition version moved since the proposal, the accept is refused. Discard drops the proposal.

Each call runs under the dedicated UI helper cap of 3 fuel and 60 seconds rather than drawing from the mission's remaining execution fuel budget, so a person can always edit an out-of-fuel mission or a mission with no fuel budget. Its fuel is shown in the edit view and recorded as UI helper overhead associated with the mission, never as a session (decisions 0910 and 1013).

## Alternatives

- Debit chat helper calls against the mission's execution fuel budget. Deadlocks when the mission is paused at `waiting_fuel`.
- Mutate running mission fields directly. Races in-flight steps and bypasses `1506` definition-hash pinning and `1507` person-lock semantics.
- Give the model the CLI and let it run `vapor mission edit`. The edit would apply without the person, and a client running unattended with a shell is a wider risk.

## Consequences

- Mission editing validates proposed `1506`/`1507` definition patches in dry-run mode, stamps accepted fields as person-locked, and records the proposal id in the mission journal.
- The chat messages stay with the mission's host-local records. They are not a session: no trail, no cell, and no place in session comparisons (decision 0910).
