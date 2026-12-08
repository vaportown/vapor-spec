# 0003. A trail is the one record of a session across harnesses

## Status

proposed

## Context

A session can switch between harnesses: Vapor switches it at a usage limit by the routing rules, and a person can switch it by hand to change model or harness. Each client keeps its own record of a conversation under its own id, and a new harness starts a new one. All three clients also write the agents they start inside a session (subagents, reviewers, and ultra mode workers) to separate files. Fuel, rendering, context handoff, and Forum references all need one place that describes the whole session.

## Decision

A trail is the one record of a session, whichever harnesses it ran on. The relation is one to one: a session has one trail from the moment Vapor first hears of it, and a trail describes one session.

Each stretch of the session on one harness has its own native session, the client's own record with the client's own id. The trail holds one segment per stretch. A segment names its harness, provider, client, and native session, and why it started. A switch is one segment ending and the next starting, each with the reason `switch`, its cause (`limit`, `manual`, or `manager`), and how context was carried (`trail`, `fork`, or `none`). A model change in place starts no segment and is recorded as a change of facts.

An agent that a client starts inside the session is a lane of the same trail, linked to the trail event that started it. Lane 0 is the main conversation and continues across segments. A session that Vapor starts for another session or for a mission holds its own harness and lease, so it has its own trail, and that trail names what started it.

## Alternatives

- One trail per native session, linked by parent pointers. Every fuel query becomes a walk across trails, a switch splits one conversation into several records, and lists fill with reviewer runs.
- One flat list of events with a flag for child agents. It loses the order within each child and makes paging the main conversation scan every child.
- Copy each native session into a common format at every switch. Every existing converter between clients loses detail by its own documentation, and the copy would hold content that Vapor promises not to keep by default.

## Consequences

The line between a lane and a separate trail is whether the work holds its own lease. A session's fuel includes every lane. A heavily parallel session can hold hundreds of lanes, so readers page lanes as well as trail events. Forum and other records cite a session's trail, a turn, or one trail event, and those references survive every switch.
