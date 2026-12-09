# 1902. One claim chain and a lease

## Status

proposed

## Context

At most one of the person's computers may run a mission's unattended work at a time, across sleep, lost connections, and forced moves.

## Decision

Each kept mission has one claim chain of signed versions, each naming its parent, appended by the relay only at the head; the version number is the fencing number in every effect key, and child missions are fenced by their top mission's claim. A host commits an unattended step or starts an unattended outside effect only while it holds the claim and its lease has not run out on both its sleep-counting clock and its calendar clock, measured from when it sent the request that last confirmed the claim; if the two disagree beyond a small bound, or the calendar clock changes, or anything suggests the computer was suspended, the lease is void until the host confirms online. Before sleep a host voids its leases and tells the relay. After a forced move, the new claim holder waits out the old lease unless the person chooses to start at once, after being told the work may run twice. While the relay can be reached, an unattended outside effect starts only after the relay accepts its intent at the current claim; the relay refuses every row at a stale claim except reports. Checks happen inside the committing transaction and again at the moment a later act reaches outside Vapor. A computer whose clock may stop in suspend, including by default any that runs under a hypervisor, does not act unattended offline unless qualified and, under a hypervisor, declared safe by the person. These rest on stated assumptions: the relay follows its rules, clocks run at bounded rates, a reboot voids leases, restored stores are caught, every act reaches outside within its bound, and device keys are not stolen. They are assumptions, not proofs.

## Alternatives

- A confirmation window with no delay after a force: a cut-off holder's steps would overlap the new holder's.
- A lease alone without intents: the new holder would not know what the old one started.
- The claim inside the step number: unreadable addresses.
- The claim as a row with one writer: two hosts writing one fence would resolve last-writer-wins.
- Continuing offline without bound, or stopping at the first lost connection.

## Consequences

- Every kept mission works for its lease without vapor.town, then waits.
