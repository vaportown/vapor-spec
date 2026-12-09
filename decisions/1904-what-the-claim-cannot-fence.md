# 1904. What the claim cannot fence

## Status

proposed

## Context

A guarantee about missions is worth only as much as its stated limits.

## Decision

Vapor says plainly what moving a mission does not stop: an agent's turn already running can act outside Vapor until it ends, which can take hours; processes it started, jobs it scheduled, work it started with a harness vendor, and the person's own sessions keep going; a pause between Vapor's last check and an act can let an offline computer's act land after the mission moved; and a machine frozen without notice, such as a paused virtual machine, can keep working for at most its remaining lease after it resumes, while computers that sleep normally cannot. It also says that if vapor.town misbehaved a mission could run on two of the person's computers at once, and that vapor.town cannot move a mission the person did not move, because every move is signed by the person's own device. After a forced move, every outside effect the old claim holder started without a known result is shown as uncertain and never repeated without the person.

## Alternatives

- Claiming a guarantee without the limits: the person would trust a promise the system cannot keep.

## Consequences

- The Devices screen and the public text carry the same words.
