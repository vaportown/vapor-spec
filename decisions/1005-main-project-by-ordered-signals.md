# 1005. The main project is chosen by signals in a fixed order

## Status

proposed

## Context

A session can work in several repositories, and a surface shows one project for it. The owner asked that the main project be identified by how often the session works on pull requests in it. That rule needs a fallback for sessions with no pull request, and tie-breaks.

## Decision

For each turn, Vapor counts five signals per project, over every lane the turn started, and compares them in this order:

1. Distinct pull requests the session created or pushed to.
2. Distinct commits made and branches pushed.
3. Distinct files created, edited, deleted, or moved by tools.
4. Distinct forge objects of the project that were read or mentioned.
5. Whether the turn's working folder lies in the project.

The project with the greatest count on the first signal wins, and each later signal only breaks a tie on the ones before it. Ties on all five go to the previous turn's main project, then to the smallest project id. A session uses the same order with counts over the whole session, and ties go to the project of its first working folder. Each result records which signal decided it.

A turn with no signal keeps the previous turn's main project. Every project the session touched stays listed with its counts.

## Alternatives

- A weighted score. It is harder for a person to predict and for a test to state, and the weights would be tuned without data.

## Consequences

- One pull request in one repository outranks forty edited files in another, as the owner asked.
- A session's main project can change as its work goes on, and surfaces show the current value.
