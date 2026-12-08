# 0906. Answers to detected items go back as one prompt

## Status

proposed

## Context

A question that Vapor found in an agent's answer (decision 0904) has no client callback to answer. The agent has ended its turn and waits for the next prompt. A person may answer several questions from one turn at once, for example from the menu bar.

## Decision

Answers go to the session as its next prompt, through the answer path named `prompt`. Vapor composes one prompt per group, which is one turn, from every item answered in one submission: each item's ask followed by the person's answer. Items the person skipped stay open.

The prompt rides the queue of stored commands that the wrapper reads, the same channel a manual switch uses (decision 0408), built once together with the notification records. Delivery waits until the session is ready. While the session works, the answer is queued and the record shows it as queued.

## Alternatives

- Type the answer into the terminal through Rex. Rex is not a control channel, and typing could land in the middle of the agent's output.

## Consequences

- This path depends on the command queue. Without it, for an older wrapper or an ended session, the record offers only to open the session.
- A turn started by an answer gets the ask line `Answer the agent's questions.` in its digest.
