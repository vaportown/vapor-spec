# 0203. Loose schedules in the daemon

## Status

proposed

## Context

The owner wants loose scheduling as the default: a mission runs daily, and Vapor manages when. Whether a run can start depends on state that only the daemon sees: harness usage left, the mission's fuel budgets, and whether a run is still open. A laptop sleeps, and a daemon stops.

## Decision

The daemon cuts time into periods (the local day for a daily schedule, the local week, the clock hour, or intervals from the trigger's creation) and fires at most once per period. Inside a period it aims at a stable offset derived from the trigger's id, so many daily missions do not start together and one mission runs near the same time each day. Hard conditions (harness usage left, room under the concurrency cap) defer a firing. While a mission's fuel budget is spent, its trigger's wake is recorded and held, and the manager is woken with it when fuel replenishes, so the manager still decides whether to run; soft conditions (mains power, a network route, the person idle or away) stop applying as the period's deadline nears. Due times are wall-clock rows, so they survive sleep and restarts. Every deferral and miss is recorded with its reason. After sleep, a schedule fires once for the latest missed period and reports how many were missed. The daemon never wakes the machine. An exact time is available by choice.

A mission's wake names the trigger, the period, how late the firing is, and how many periods were missed, so the manager can reason about lateness.

## Alternatives

- The operating system's schedulers (`launchd`, background activity scheduling). They cannot see harness usage, fuel, or open runs, and they differ on Linux.
- Cron expressions as the only form. The exact time becomes the default, which is the opposite of the request.
- Wake the machine to run. It spends battery on work the person did not ask to run at that moment.
- Replay every missed period. A weekend asleep would start a backlog of sessions.

## Consequences

A loose schedule can run late or miss a period, and it says why. The daemon must detect sleep and wake. A person who wants every missed period replayed sets that on the trigger.
