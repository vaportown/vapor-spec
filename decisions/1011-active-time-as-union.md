# 1011. Active time is a union of working intervals

## Status

proposed

## Context

The owner wants each session to show how long it worked, without the pauses between turns. A session can run several lanes at once, such as subagents or ultra mode, and a turn can stop inside itself to wait for the person.

## Decision

Each turn of each lane gives a working interval from its start to its end. An open turn of a live session ends now, and an open turn of a session that is no longer live ends at its last trail event.

From each interval Vapor removes the spans in which the turn stayed open and waited on the person: a permission request, a question, a plan awaiting approval, or a hold. A pause that ends the turn, such as a usage limit, an error, or an interruption, ends the interval there.

Active time is the length of the union of the remaining intervals over all lanes. Pauses between turns lie outside every interval.

## Alternatives

- The sum of turn durations. It counts parallel lanes twice.
- Wall time from first to last event. It counts the pauses.

## Consequences

- Full accuracy needs the pause intervals of Vapor's turn states (decision 0900). Until they exist, approval and question trail events give the spans for permission requests and questions.
- A turn with a duration but no times adds its duration outside the union, and the session's active time is marked partial.
- The merged intervals are kept, so a surface can draw when the session worked, not only for how long.
- Helper calls are not sessions and add no active time (decision 0910).
