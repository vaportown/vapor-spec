# 1806. One rule for each limit

## Status

proposed

## Context

Trigger sessions, missions, and plugins had different limits on how many sessions run, different launch deadlines, and approvals that applied differently to sessions no person started, for no stated reason.

## Decision

Per mission, one setting bounds the sessions running at once, with a default per built-in definition. Per host, one setting bounds sessions that an effect started rather than a person. Over either limit an already-planned start waits and runs in firing order when a slot frees, while rule firings matching a mission at its parallel-session limit or waiting for fuel enter `mission_mailbox` in `state = 'held'` (coalescing by key with per-rule age expiry; decision 1807). One launch deadline, owned by the kernel: a started session attaches in time, or its outcome is unknown and the person is asked, and nothing is retried automatically. One approval policy: the approvals mode is a scoped setting that applies whoever started the session, and an unattended session whose approval reaches the person waits visibly.

## Alternatives

- Separate limits per source: no reason was ever stated for them.

## Consequences

- The defaults are 1, 4, and 8 sessions per mission for the three built-in definitions, and 8 unattended sessions per host.
