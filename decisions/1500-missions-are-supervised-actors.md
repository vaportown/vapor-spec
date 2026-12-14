# 1500. Missions are supervised actors

## Status

proposed

## Context

Vapor sits above harnesses: it can start one, type a prompt at a turn boundary, answer the harness's own questions, stop it, and read its trail, but it has no hook into the model loop. Missions, triggers, plugins, approvals, and routing each had their own way of deciding and acting, with different failure rules. One shape for all of them makes each explainable and safe in the same way.

## Decision

A mission is a small supervised actor with a minted id, an address in the reference grammar, a state record with a revision, one ordered mailbox, a pinned definition, a journal, and children (sessions and child missions). Every reason to act is a mailbox entry first; control entries from the person go first. The daemon is the root supervisor through one reserved actor that runs the global definition. A child's start, exit, loss, stall, and deadline reach its parent as entries. A lost session is restarted only once its old process is observed gone, never on a fence alone; a mission that is ending starts nothing; an ended mission leaves no child behind, handing any it cannot see end to the root with a Decision for the person. After a restart, the daemon rebuilds missions from their stored records and settles started effects; it does not replay the event log. Wakes and the single run slot of the earlier mission design become mailbox entries and per-mission limits, so the statements about wakes and runs are retired.

## Alternatives

- Event sourcing all state: replay determinism to maintain across every version, and state that lives in several stores cannot be folded from one log.
- Embedding an actor runtime such as the BEAM: tens of MiB and a second runtime, and message passing is not the hard part; durability, keys, and the terminal boundary are.
- Owning the model loop from outside the harness: earlier attempts fought the harness.
- A graph language for workflows: a second way to say what rules and a program say, and a data language that grows into a poor programming language.

## Consequences

- Recovery is "load rows, settle started effects", which is short and testable.
- Sequences are rules on a child's exit, or a program.
- Formal models of the step, supervision, moves, definitions, effects, and the grant to decide check these properties.
- Decisions 0300 and 0301 are superseded by this record.
