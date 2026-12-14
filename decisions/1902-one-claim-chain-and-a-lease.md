# 1902. One claim chain and a lease

## Status

proposed

## Context

At most one of the person's computers may run a mission's unattended work at a time, across sleep, lost connections, and forced moves.

## Decision

Each kept mission has one claim chain of signed versions, each naming its parent, appended by the relay only at the head; the version number is the fencing number in every effect key, and child missions are fenced by their top mission's claim. A host commits an unattended step or starts an unattended outside effect only while it holds the claim and its lease has not run out on both its sleep-counting clock and its calendar clock, measured from when it sent the request that last confirmed the claim (`claim.lease`). A host voids its lease and confirms online before its next unattended act strictly upon a sleep-counting versus calendar-clock suspend jump, a sleep or hypervisor resume notice, lease-expiry overrun (`now_mono >= lease_deadline_mono`), or a peer-reported higher claim version; a network change or a late local scheduling wake alone does not void an unexpired lease (`claim.suspicion-voids`), so offline leases survive losing Wi-Fi. Before sleep a host voids its leases durably and tells the relay (`claim.park`).

After a forced move, the new claim holder waits out a lock delay covering the maximum remaining lease plus clock-skew bound across every unparked prior claim holder since the fenced carry (closing transitive `A -> B -> C` forced-move hops) unless the person chooses to start at once after being told that work may run twice (`claim.lock-delay`, `claim.start-now-person`). Unattended outside effects do not wait on synchronous WAN intent writes before starting (`claim.intent-write-ahead` is retired); the relay refuses every synced mission row written at a stale claim except reports (`claim.owned-rows-fenced`), and store-restore recovery is gated on durable relay fence confirmation, the relay's newest accepted carry, and any required lock delay (`claim.restore-gated`). Checks happen inside the committing transaction and again at the moment a later act reaches outside Vapor. A computer whose clock may stop in suspend, including by default any that runs under a hypervisor, does not act unattended offline unless qualified and, under a hypervisor, declared safe by the person. These rest on stated assumptions: the relay follows its rules, clocks run at bounded rates, a reboot voids leases, restored stores are caught, every act reaches outside within its bound, and device keys are not stolen. They are assumptions, not proofs.

## Alternatives

- A lock delay covering only the immediately preceding claim holder: a transitive `A -> B -> C` forced move while `A`'s lease is still live would let `C` start before `A`'s lease expires.
- Voiding leases on network interface changes or late timer wakes: losing Wi-Fi or CPU contention would kill offline leases immediately.
- Synchronous WAN intent write-ahead before every unattended outside effect: stalls local mission execution on relay round trips and duplicates the carry-bound forced-move recovery in decision 1905.
- The claim as a row with one writer: two hosts writing one fence would resolve last-writer-wins.
- Continuing offline without bound, or stopping at the first lost connection.

## Consequences

- Every kept mission works for its lease without vapor.town, then waits.
