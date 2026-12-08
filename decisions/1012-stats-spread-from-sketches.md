# 1012. Session statistics come with their spread, from mergeable sketches

## Status

proposed

## Context

A session's widget compares its turns, fuel, and active time with all of the person's sessions, on every host they use. Decision 1104 owns the drawing: a bullet bar that ends at the 90th percentile, with a tick at the median. The data behind it must merge across hosts without moving every session's row to every device.

## Decision

For each of turns, fuel, and active time, Vapor supplies the session's value, the median and 90th percentile of all sessions, and the session's percentile rank, with the population size and the time the figures are current as of.

Each host keeps one partial per statistic for the sessions it ran: a count, a sum, a maximum, and a DDSketch. A DDSketch is a quantile summary with logarithmic buckets (Masson, Rim, and Lee, 2019). Merging two of them adds bucket counts and loses nothing, and any quantile or rank read from it is within 1% relative error. Counts, sums, and maxima merge exactly. A newer partial from a host replaces the older one whole, so a session is never counted twice.

The population is sessions started by a person or by a mission's working session. Managers, graders, and helper calls stay out, and so does overhead fuel (decision 1013).

## Alternatives

- Choose a single fill fraction here. The drawing belongs to decision 1104.
- Compute exact quantiles. Every session's value would have to reach every device.

## Consequences

- Sessions on the person's other devices join the comparison through one small partial per host.
- A host whose partial is out of date is named, so a surface can mark the comparison as of its time.
- The widget query stays under 1 ms at 50,000 sessions on one host.
