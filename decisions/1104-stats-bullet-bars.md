# 1104. Session stats as bullet bars

## Status

proposed

## Context

The owner asked for compact statistics, readable at a glance, that compare a session with all sessions, with transitions that are pleasant to watch. Bars are welcome, and other forms are allowed. The session panel has room for a small floating widget of about 196 by 96 points.

## Decision

Turns, fuel, and active time each draw as a bullet bar: a fill for this session, a tick at the median session, and a scale that ends at the 90th percentile, with a chevron when the value passes it. The percentile rank is in the tooltip and the accessibility value, never drawn as length. Models draw as one stacked bar of shares in shades of ink, so a model never looks like a project colour. Expanding the widget adds a strip that shows when the session was active.

Digits roll toward a new value and bars grow on the same spring the grid uses. Under reduced motion, both become short crossfades.

## Alternatives

- Radial gauges. Each takes a square per value and compares poorly with the next.
- Sparklines of history. A session's total has no history of its own to plot.
- Percentile numbers alone. They are precise but slow to read.
- Three separate model bars. They hide that the shares add to a whole.

## Consequences

- The widget needs the median and 90th percentile per statistic from decision 1012.
- Until totals merge across hosts, the widget compares with this host only and says so in its tooltip.
- Helper overhead (decision 1013) is shown on its own line and is in no bar.
