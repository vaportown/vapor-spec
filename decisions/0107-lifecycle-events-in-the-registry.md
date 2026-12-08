# 0107. Trail lifecycle events are a short list in the event registry

## Status

proposed

## Context

Triggers bind to events in one durable log in the daemon, whose registry defines every built-in event name. A busy session produces thousands of trail events an hour, most of them tool calls and content. The trail index lives in its own file, apart from the log's store, so a trail fact and its log event cannot commit in one transaction.

## Decision

Trail events are not log events. The trail store reports a short list of facts to the log: a trail opening, a native session joining it, a turn of the session starting and ending, the running fuel figure as a state report at a limited rate and at every turn end, settlement, and three recorded facts (a routing decision, an outcome, and the first unknown record of a client version). A switch is the log's own switch event, and the trail records it as one segment ending and the next starting. Each lifecycle event carries ids and numbers only. The trail store commits its change first, then appends the event with an id derived from that change, and at start it re-sends what the log lacks, so each fact reaches the log once.

## Alternatives

- Write every trail event to the log. Triggers would filter a flood, the log would either hold content or be useless for rendering, and the log's retention would become the trail's.
- Register one log type per trail event kind. A turn end and a switch would each be reported twice under two names, and triggers would have to learn which one to bind.

## Consequences

A trigger can react to a turn ending and cannot react to one tool call. If that need appears, it becomes a new registered type, not a new store. A segment end, a lane end, and a question stay readable through the trail routes.
