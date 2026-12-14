# 0303. The manager chooses the shape and the daemon guarantees it

## Status

superseded by 1505

## Context

The owner's theory is that an agent orchestrator can produce any topology a graph-based workflow system encodes, and asks whether a local workflow runner belongs in missions. A manager is also a model: it can time out, return nonsense, or be steered by text that arrives in a webhook.

## Decision

No workflow engine is embedded and no graph language is added. A mission's shape comes from its instructions, optional named parts of its work with an optional straight-line order, and the manager's decisions. Large fan-out runs inside one session under ultra mode. The daemon validates every decision against a fixed set of kinds, holds it to the mission's limits on parallel sessions, effort, ultra mode size, fuel, and waiting, applies it once, and refuses one made against instructions that have since changed. When the manager names ultra mode on or off for a session, routing keeps that choice. Every wake the manager decides on has a default the daemon applies without a model. Outside text reaches the manager only labelled as data, and a person's pause, stop, or end outranks any decision not yet applied.

## Alternatives

- Embed a durable-execution library. None fits the licence, storage, and size constraints of the daemon.
- Add a small graph definition per mission. It is a second way to say what the instructions already say, and the manager would have to obey or contradict it.
- Trust the manager's output and act on it directly. One bad turn could start unbounded work.
- Encode every policy as rules and drop the model. That loses the owner's hourly case, where judgment decides whether a late run is still worth starting.

## Consequences

A mission keeps running when every manager turn fails. The decision schema is a versioned interface, and the table of defaults is behaviour with its own tests. If a later need shows the limit of a straight-line order, parts are where a graph would attach.
