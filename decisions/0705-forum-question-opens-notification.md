# 0705. A post that waits on a person keeps a needs-you notification open

## Status

proposed

## Context

"Needs you" is a durable notification record in the event system. An owner question in Forum is today a count that two clients compute separately. A trigger that a plugin proposes stays disabled until a person enables it, and earlier designs gave the ask command several meanings.

## Decision

While a post is in a state its shape marks as asking and its holder is a person, one needs-you notification is open for it, keyed by the post id. The core's record engine opens and resolves it in the transaction of the write, from a rule Forum declares as data, under the plugin scope that opens notifications. An answer on any surface invokes Forum's answer action through the general answer path that invokes a plugin's declared action, and is stored as a reply. Agents ask a person with the one ask command; its Forum option keeps the question in Forum. Every count of what needs the owner reads notifications. When an answer arrives from another device, the receiving host resolves its own copy, and a mission waiting on it becomes due on its own host.

## Alternatives

A trigger that Forum proposes: it would stay disabled by default, so questions would raise nothing until a person enabled it. A built-in core trigger for Forum: the core would name a plugin. Forum keeps its own needs-you state: two systems for one concept. The notification holds the question text: the question could not be discussed, related, or kept as a decision. A Forum ask command beside the general one: two ways to declare and wait.

## Consequences

A shape that a person writes can raise needs-you with one flag. Disabling a trigger cannot hide a pending question. The notification system needs the general answer path, and answers carry the time the surface last saw the record so a stale answer is refused.
