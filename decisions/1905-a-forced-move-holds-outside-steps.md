# 1905. Forced-move recovery bound to carry hash and dead-letter receipts

## Status

proposed

## Context

The person can force a mission away from a host that cannot be reached, so that the mission runs elsewhere in one confirmation gesture (decision 1901). A forced move cannot ask an offline holder what it committed after the last synced carry. Before a mission's requirements can refuse a host, each host also has to describe what it can do with each installed harness, not only whether one is installed.

## Decision

- Each host describes each installed harness by a closed list of capabilities. A value is `yes`, `no`, or `unknown`, from the product's table of qualified versions and a read-only help-text probe, with the more limiting value winning. The permission modes a harness can start in are one capability, and a mode counts only where Vapor's adapter passes nothing but arguments on that harness's closed allow-list.
- A claim version, a move request, and a force count only if their signer is an active member holding the required capability when the act is appended or used (`claim.authority-at-use`). Claim holders follow one another only by a release or a force, and the relay accepts a mission's rows only from the current holder at the current claim number (`claim.holder-by-rule`).
- After a force, the relay serves a displaced holder nothing of the mission except the forced-away notice, and accepts from it only a signed dead-letter tenure receipt reporting what committed during its displaced tenure (`claim.forced-away-served-nothing`).
- Every carried planned effect is re-keyed to the importing host's claim at import (`transfer.import-rekey`). A park speaks only for the parked host's own tenure; when every prior claim holder since the fenced carry parked at that carry, the new holder resumes the carried epoch immediately with no lock delay (`transfer.clean-park-own-tenure`).
- When at least one prior holder did not park at the fenced carry, the person's single signed forced-move confirmation gesture (decision 1901) displays the carry's checkpoint age and binds `resume_after_delay` to `carry_hash`: carried in-flight outside effects are imported as `unknown` (`journal.unknown-no-repeat`), and timers overlapping the lock delay (`claim.lock-delay`) are held in the mailbox until the delay expires (`transfer.forced-no-auto-duplicate`).
- Signed dead-letter tenure receipts from displaced claims since the fenced carry may resolve imported `unknown` effects (`transfer.forced-every-claim`). If no displaced host reports steps committed after `carry_hash` before `resume_after_delay` fires, the mission resumes automatically when the lock delay expires; if a displaced host reconnects and uploads a signed dead-letter tenure receipt showing post-`carry_hash` committed steps before `resume_after_delay` fires, Vapor downgrades the mission to `Paused` requiring the person's inspection (`transfer.forced.dead-letter-pause`).

## Alternatives

- Multi-part `late-batch` uploads, relay serve-order receipts, and a 1-hour split quarantine between internal and outside steps. Rejected because it breaks single-gesture mobile takeover while adding relay state-machine complexity beyond what `carry_hash`-bound `resume_after_delay` and dead-letter tenure receipts require.
- Letting the new holder act immediately without waiting out unparked leases or importing in-flight effects as `unknown`. Rejected because an unparked displaced holder could duplicate an outside effect before its lease expires.
- Waiting for every displaced holder without bound. Rejected because a dead laptop would stop the mission permanently.

## Consequences

- Parked transfers resume immediately; forced moves over unparked holders confirm once, wait out the transitive lock delay, and pause for review only when a displaced host proves post-`carry_hash` divergence before resume.
- `transfer.forced-served-entry`, `transfer.late-batch`, `transfer.late-batch.result-update`, and `transfer.forced-outside-result` are retired in favour of `transfer.forced.dead-letter-pause`.
