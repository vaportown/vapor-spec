# 1510. One-way decision notification projection and mission kernel cutover gates

## Status

proposed

## Context

`vapor-kernel` implements the Mission Actor v2 state machine, mailbox, and decision lifecycle in zero-I/O Rust verified by mutation tests and `vapor-sim` deterministic simulation, while `vapor-store/src/notifications.rs` runs the live v1 `notifications` table. Today `VAPOR_KERNEL` defaults to `off`, and `docs/mission-actor.md` notes that store-backed crash recovery against real SQLite is not yet simulated.

Building bidirectional synchronization between `vapor-kernel`'s decision state machine and `vapor-notify`'s notification state machine would create split-brain bugs when answers or snoozes race across v1 and v2 routes.

## Decision

1. **Single-authority one-way projection (`kernel_decisions` -> `notifications`):**
   - For kernel-owned Decisions, `kernel_decisions` is the sole lifecycle authority (`open`, stage, `answered`, `withdrawn`, `expired`). Opening, answering, withdrawing, or expiring a Decision at the person stage writes its projection row into `notifications` inside the **same SQLite transaction**, and active inbox projection queries select `WHERE state != 'resolved'`.
   - Legacy `vapor-notify` mutations MUST NOT alter lifecycle state on kernel-backed rows in `notifications`. Answers arriving through `/v2/notifications` for a kernel-backed item route into the kernel's conditional answer transaction (first-wins) and update `kernel_decisions`, `notifications`, Forum question state, and the event log atomically.
   - UI-only delivery metadata (`snoozed_until`, `acknowledged`) lives on the `notifications` projection row guarded by `WHERE state != 'resolved'`, suppressing repeat banners and reminders until `snoozed_until` without mutating `kernel_decisions`, extending `Decision.deadline`, or fabricating an answer.
2. **Question payloads, non-Decision pauses, and passive digest `asks`:**
   - `DecisionKind::Question` offers 1 to 8 named `Choice`s and supports optional byte-bounded `Text` and `Multi` answer payloads validated whole at ingress under decision 1613 (`typed-prompt.refuse-control`), preserving free-text and multi-choice question flows inside one Decision record.
   - Terminal or browser pauses with no structured Decision choices (such as interactive sign-in handoffs or raw terminal pauses) emit `open_only` notifications that focus the session or browser window without creating a second answer authority (`session.turn.pause-notification`).
   - Extracted turn-digest `asks` and side-note follow-ups from decision 0903 stay on the stored turn digest for inline display and single-prompt reply (decision 0906) without minting passive `notifications` rows; decisions 0904 and 0905 are superseded by this record.
3. **Objective promotion gates before `VAPOR_KERNEL=on` becomes the default:**
   - **Gate 1 (Store-backed crash recovery):** Crash-recovery simulation passes against SQLite, testing crashes before and after every transaction kind and verifying recovery from stored rows.
   - **Gate 2 (Dual-route parity):** Integration tests verify single-transaction atomic answers and first-wins conflict handling across both `/v2/missions/{id}/decisions/{did}/answer` and `/v2/notifications/{nid}/answer`.
   - **Gate 3 (Shadow-to-on soak):** `VAPOR_KERNEL=shadow` -> `on` soak passes with zero orphaned child stays, zero lost wakes, and v1/v2 projection parity.
   - **Gate 4 (Decoupled program rollout):** Rule-only and session missions may promote to `VAPOR_KERNEL=on` independently of `vapor-program` JS execution, which remains gated on decision 1708's compute-only worker confinement and hostile-corpus pass.

## Alternatives

- Synchronize `kernel_decisions` and `notifications` bidirectionally via background reconciliation. Rejected because two mutable state machines race on concurrent answers and snoozes.
- Keep minting passive `notifications` rows for extracted turn-digest `asks` and side notes (decisions 0904 and 0905). Rejected because inline turn-digest replies need no `Decision` lifecycle or notification inbox clutter.
- Block `VAPOR_KERNEL=on` until `vapor-program` JS workers ship on every OS. Rejected because rule-only missions gain actor supervision without waiting on JS worker confinement.

## Consequences

- Released CLI, TUI, Mac, and iOS notification surfaces read kernel Decisions through the projected `notifications` table with zero split-brain state.
- Cutting over `VAPOR_KERNEL=on` by default is governed by four objective, testable gates rather than an ad hoc date.
- Decisions 0904 and 0905 are superseded by this record.

### Open risks

- Maintaining v1 and v2 mission routes side by side until all paired devices upgrade increases test surface during the transition window.
