# 0305. A journal beside mission state, and manager text kept local

## Status

superseded by 1502

## Context

Before this change nothing recorded why a mission did not run. The manager now writes reasons, focus text for each session, and notes, which are text a person or an agent wrote and which Vapor's public privacy wording, the privacy page at `https://vapor.town/privacy`, has to cover.

## Decision

State stays in records. Every change of state writes a journal entry in the same transaction, entries are never changed after they are written, and the scheduler never reads them. Every skip, deferral, default, refused decision, and stop is journaled with its reason, so Vapor can say why a run started, did not start, paused, or stopped. Run lifecycle changes also emit events, which carry ids, reasons, and numbers and no text a manager or session wrote. Manager text is stored in the mission tables on the machine that runs the mission, never in a trail. It reaches another device only through the relay to a client the owner signed in. Old entries are reduced to their kind, ids, times, and fuel figures after a retention period.

## Alternatives

- Make the journal the source of truth and derive state by replay. That rewrites working code and adds replay determinism to maintain.
- Use only the event log. Plugins read it and apps receive it, so it must not carry manager text.
- Use the trail. The trail records sessions, and a skipped wake has no session.
- Keep manager text on the host only. The iOS app and a Field on another Mac would then show a mission's runs without the reasons behind them.

## Consequences

Each transition writes one more row, and a property test holds the rule that no transition skips its entry. The relay needs typed public formats for mission routes, because removing fields by name cannot tell manager text from any other string. The privacy page at `https://vapor.town/privacy` names where mission text is kept and who can read it.
