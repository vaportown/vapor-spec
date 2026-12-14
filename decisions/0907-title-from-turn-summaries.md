# 0907. Session titles come from turn summaries

## Status

superseded by 0915

## Context

A session's title sits in a list beside its project chip and its newest turn summary. It must name what the session is about, change when the session's subject changes, and not flip back and forth. A client's own title is written once, from the first turn.

## Decision

The title is written last in the digest call of a finished turn (decision 0903), from the session's first prompt and its turn summaries, when a title is due. A title is due after turns 1, 3, 6, 12, and 24, then every 24 turns, and when the session changes project or turns from questions to work. The session summary, two to four sentences about the session as a whole, rides in the same call under the same rules.

The model's default answer is `keep`. Code then applies these checks before a new title takes effect:

- 2 to 6 words and at most 48 characters, in sentence case.
- No project or repository name, because the project chip sits beside it.
- No large word overlap with the newest turn summary.
- No return to any of the last three titles, so a title never goes from A to B and back to A.

A title the person set is never replaced, and a rename during a call wins over the call's result.

## Alternatives

- Keep the client's own title. It is generated once, on the first turn.
- A title call on every turn. It costs fuel each turn and makes titles flap.

## Consequences

- A title can lag a change of subject by a few turns.
- A due title costs no extra client start, because it rides in the turn's digest call.
