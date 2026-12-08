# 0407. Ultra mode uses each client's own parallel mechanism

## Status

proposed

## Context

The owner wants one vendor-agnostic ultra mode that sets a harness up to work in parallel, always on mid-tier models. Each client already ships a parallel mechanism: Claude Code's dynamic workflows, Codex's ultra effort level with subagents, and Antigravity's swarm command, still in preview. They differ in settings, in whether the lane model can be forced, in caps, and in what happens at a usage limit. Wording alone gives no bound on usage. Fuel budgets exist only in missions, and the missions design owns the stop protocol, including an in-turn guard for ultra mode.

## Decision

Each client supplies an ultra mode adapter with five parts: launch settings, the prompt nudge, the lane model and effort, a concurrency cap, and the client's own spending cap. An ultra mode size (small, medium, or large) sets the cap wherever the client has one and is stated in words where it has none. The owner asks only for a relative effort and ultra mode on or off, so a manager's choice of size is a proposed addition (`routing.ultra.size`). The lead and its lanes are asked for mid-tier models. Where the lane model cannot be forced, the trail records the models the lanes ran on, and a lane outside the set stops the router from choosing ultra mode by itself on that harness until a person allows it.

The router turns ultra mode on by itself only for a client whose mechanism passed a live test, only on a provider login with enough headroom, and only one ultra mode session per provider login at a time by default. Under a fuel budget, the daemon's in-turn guard stops the session, and where the client has its own spending cap Vapor sets it from the session's reserve. A progress list in the trail lets another harness continue an ultra mode run from the finished units.

## Alternatives

- **Vapor's own fan-out over several sessions.** It duplicates three runtimes and cannot share a lead's context.
- **Prompting only.** No bound on usage, and ignored in unattended Claude Code runs.
- **A stronger model for the lead when the work is hard.** Better plans at a higher cost, and against the owner's text.
- **Leave the client's own cap unset and rely on the daemon's guard.** The daemon sees spend only after a request reports it, while the client can stop before its next request.

## Consequences

- Three behaviours behind one name, with the differences recorded as abilities of each harness.
- Antigravity is prompt-only, and the router does not choose it for ultra mode by itself until its live test passes. A person can still choose it.
- Managed Codex harnesses cannot run ultra mode, because no cap can be set on them. The owner asks for ultra mode on every harness, "or whatever is required in the harness", so this limit is proposed in `session.ultra.unavailable` and waits on the owner.
