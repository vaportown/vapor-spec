# 1805. Mission-scoped records and the answer path

## Status

proposed

## Context

Sessions of one mission need a shared place to work, without ambient sharing. A question an agent asks reached the person through notifications, Forum, and database triggers.

## Decision

A record can be scoped to a mission: its sessions reach it only through grants written in its definition, never records of another mission without the person's grant, and only the person removes or moves the scope. A Forum thread may be scoped to a mission, and each kept mission has at most one discussion thread. Each thing that needs a person is one Decision; its notification delivers it, an agent's question is shown in Forum as a question post naming it, and answering either answers the Decision once, with the post's state written in the same transaction. A pause that needs the person raises a Decision. A Forum question's change of state is recorded as an event in the same transaction, so missions wake on events rather than database triggers.

## Alternatives

- An implicit shared space for a mission's sessions: ambient, and it escapes the rule that authority only narrows.

## Consequences

- Decisions are the source of truth; posts and notifications are their projections.
