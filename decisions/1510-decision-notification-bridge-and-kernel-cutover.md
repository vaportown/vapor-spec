# 1510. One-way decision notification projection and mission kernel cutover gates

## Status

proposed

## Context

`vapor-kernel` implements the Mission Actor v2 state machine, mailbox, and decision lifecycle in zero-I/O Rust verified by mutation tests and `vapor-sim` deterministic simulation, while `vapor-store/src/notifications.rs` runs the live v1 `notifications` table. Today `VAPOR_KERNEL` defaults to `off`, and `docs/mission-actor.md` notes that store-backed crash recovery against real SQLite is not yet simulated.

Building bidirectional synchronization between `vapor-kernel`'s decision state machine and `vapor-notify`'s notification state machine would create split-brain bugs when answers or snoozes race across v1 and v2 routes.

## Decision

1. **Single-authority one-way projection (`kernel_decisions` -> `notifications`):**
   - For kernel-owned decisions, `kernel_decisions` is the sole state authority. Opening, answering, snoozing, or expiring a decision at the person stage writes its projection row into `notifications` inside the **same SQLite transaction**.
   - Legacy `vapor-notify` state mutations MUST NOT directly mutate kernel-backed rows in `notifications`. Answers or snoozes arriving through `/v2/notifications` for a kernel-backed item route into the kernel's conditional update transaction (first-wins) and update `kernel_decisions`, `notifications`, Forum question state, and the event log atomically.
2. **Objective promotion gates before `VAPOR_KERNEL=on` becomes the default:**
   - **Gate 1 (Real-SQLite crash recovery):** Store-backed crash-recovery DST passes against real SQLite (testing crashes before and after every transaction kind and verifying recovery from stored rows).
   - **Gate 2 (Dual-route parity):** Integration tests verify single-transaction atomic answers and first-wins conflict handling across both `/v2/missions/{id}/decisions/{did}/answer` and `/v2/notifications/{nid}/answer`.
   - **Gate 3 (Shadow-to-on soak):** `VAPOR_KERNEL=shadow` -> `on` soak passes with zero orphaned child stays, zero lost wakes, and v1/v2 projection parity.
   - **Gate 4 (Decoupled program rollout):** Rule-only and session missions may promote to `VAPOR_KERNEL=on` independently of `vapor-program` JS execution, which remains gated on decision 1708's compute-only worker confinement and hostile-corpus pass.

## Alternatives

- Synchronize `kernel_decisions` and `notifications` bidirectionally via background reconciliation. Rejected because two mutable state machines race on concurrent answers and snoozes.
- Block `VAPOR_KERNEL=on` until `vapor-program` JS workers ship on every OS. Rejected because rule-only missions gain immediate actor safety and supervision without waiting on JS worker confinement.

## Consequences

- Existing CLI, TUI, Mac, and iOS notification surfaces read kernel decisions immediately through the projected `notifications` table with zero split-brain state.
- Cutting over `VAPOR_KERNEL=on` by default is governed by four objective, testable gates rather than an ad hoc date.

### Open risks

- Maintaining v1 and v2 mission routes side by side until all paired devices upgrade increases test surface during the transition window.
