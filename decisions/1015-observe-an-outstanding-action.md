# 1015. Measure when a session owes a particular result

## Status

superseded by 2500

## Context

A quiet terminal can belong to a healthy compiler, a signed-out harness, a question for the person, or a call that stopped answering. A wrapper lifetime establishes how long its process ran. A permission receipt can establish which choice was presented. A reliability figure needs evidence that a particular action could proceed and that its result was due.

## Decision

The host identifies one outstanding action and attempt, the class of result it expects, and the duration allowed while runnable. The class defines its positive witness. A receipt for writing a key and a receipt for the client advancing are distinct. A host can record the first while still waiting for the second. A turn, tool, or helper with no applicable deadline remains unclassified.

Record identity includes host, monotonic clock epoch, session, writer generation, action and attempt. Keep the class and policy revision with the expectation. Only evidence admitted for that identity may advance the observation. A fresh snapshot can establish what is runnable now. It cannot establish what happened while the observer was disconnected. A missed deadline can label a covered interval overdue. Recovering an action needs current authority and its own effect receipt.

Count half-open intervals in integer milliseconds. Pause the runnable allowance during witnessed person or external waits. Resume from its remaining allowance. A snapshot for the same attempt can only confirm or reduce the last known remainder. A new allowance needs a newly identified obligation. For an external wait with a deadline, time past that deadline has unknown responsibility until the host establishes who can act. Withdrawn, superseded and completed attempts stop contributing. A duplicate report contributes nothing. A later wall-clock receipt does not move the observed boundary. A declared gap or suspend closes known coverage at its last proven point. If a new clock epoch cannot be related, record the break and leave its duration unavailable.

Each report gives timely runnable, overdue runnable, expected person wait, expected external wait and unknown action-time. The runnable denominator includes timely and overdue runnable time. Calculate an overdue share only when the denominator is positive. Count a confirmed outcome separately from its timing. A finished wrapper, even with exit code zero, does not witness an arbitrary outstanding result. Sum action-time across actions only when labelled as such. Computing a session-time figure needs the union of eligible intervals and an explicit rule for concurrently failed work.

## Alternatives

Inactivity timers can call a quiet compiler stuck. Measuring all wrapper time also counts signed-out and person-blocked work in the denominator. Both approaches require more evidence to distinguish a missed obligation from an expected wait.

## Consequences

A reader can distinguish a person waiting for a visible control from a host that has missed a promised response. On reconnect it can show how much of the investigation rests on unknown history. Store identifiers and durations in the local decision history. Publishing raw traces, storing a Field observation, and acting on an overdue result each need their own scope.

The [portable cases](../fixtures/session-progress/README.md) exercise a single action and attempt with synthetic times. They perform no dispatch or recovery.
