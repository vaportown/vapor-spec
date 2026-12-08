# 0910. A helper call is not a session

## Status

proposed

## Context

A person's sessions list must show the person's work. Vapor also makes its own short model calls: digests and titles of finished turns, and mission chat. If each of them were a session, they would fill the list, the counts, the comparisons, and search with work no person asked for.

## Decision

One helper runner serves every such call. It takes a tier: `small` for digests and titles, `medium` for mission chat. Every tier runs tool-free (decision 0908) and has:

- no session record, no trail, and no row in any list;
- a short `helper` lease on the harness, outside the per-login session caps;
- a cap on the fuel of each call, checked against an estimate before the client starts;
- a deadline, 60 seconds by default;
- named failures: `NoHarness`, `OverCap`, `Timeout`, `InvalidOutput`, and `DailyCap`;
- at most two calls at once per host, and one per session;
- a daily limit on helper fuel per host, past which only calls for sessions the person is looking at and mission chat run;
- a headroom bar: a provider login over 90% of its five-hour window or 95% of its weekly window is not used.

A call's fuel is overhead of the session or mission it serves, never a turn and never a session (decision 1013).

## Alternatives

- A hidden session per helper call. It pollutes counts, aggregates, and search, and every query would need a filter.

## Consequences

- Overhead fuel is its own figure beside a session's fuel and is in no comparison between sessions.
- Mission chat (decision 1110) is a `medium` caller, not a session with a trail. Its fuel counts toward the mission.
- With no eligible harness, digest jobs wait in a queue and turns show rule-based summaries meanwhile. The helper never steps up to a costlier model set.
