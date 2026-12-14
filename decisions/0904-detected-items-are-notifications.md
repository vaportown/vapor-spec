# 0904. Detected items are needs-you notifications

## Status

superseded by 1510

## Context

The digest of a finished turn (decision 0903) finds questions, pending work, and side notes in the agent's answer. A notification is the record of every need (decision 0206), and timelines and session summaries draw open requests only from notifications (decision 0607). Items kept anywhere else would give the person two lists and two counts.

## Decision

Each item that survives validation becomes one needs-you notification. Its origin says Vapor detected it from the turn summary, as opposed to a request the client declared. The notification carries the item's ask as its title, the quote as a reference into the session's content, the answer kind and options, and a group equal to its turn, so its answers can go back together (decision 0906).

Questions and pending work resolve as superseded when the person starts the next turn, in the terminal or through Vapor. When an answer through Vapor started that turn, the answered items resolve as answered. A later digest that finds the same need updates the open record instead of opening a second one.

A request the client declares, such as a permission prompt or a question tool, wins over a detected item. When both describe the same need, the detected item is dropped. A detected item never interrupts on its own: the built-in triggers that remind the person, push to a phone, or wake a mission's manager fire only on declared requests by default, and a person can edit them like any built-in trigger.

## Alternatives

- A separate item list on the session summary. It gives two sources for needs you and two counts that can disagree.

## Consequences

- The notification record gains two needs, `pending` and `followup`, and one answer path, `prompt`.
- The built-in interruption triggers gain a default filter on declared origin.
