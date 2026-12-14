# 0906. Answers to detected items go back as one prompt

## Status

proposed

## Context

An item that Vapor extracted into a turn's digest `asks` list (decision 0903) has no client callback to answer. The agent has ended its turn and waits for the next prompt. A person may answer several extracted items from one turn inline where the session's summary is shown.

## Decision

Answers to extracted digest `asks` go to the session as its next prompt (`needs-you.detected.answer-as-prompt`). Every item extracted from one turn shares that turn's group (`needs-you.item.group`). Vapor composes one prompt per turn group from every item answered in one submission: each item's ask followed by the person's answer. When the person starts a new turn in the session, whether from the terminal or through Vapor, open extracted questions and pending items from earlier turns that were not answered resolve as superseded on the digest (`needs-you.detected.superseded`), while unanswered side-note follow-ups remain available inline without creating `notifications` rows (decision 1510).

The composed prompt rides the durable command inbox queue that the wrapper reads at turn boundaries (decisions 0408 and 1613). Delivery waits until the session is idle at a prompt; while the session works, the answer waits in the queue.

## Alternatives

- Type the answer into the terminal through Rex without wrapper coordination. Rex is not a turn-boundary control channel, and typing could land in the middle of the agent's output.
- Mint a separate `notifications` row per extracted digest item (decisions 0904 and 0905). Superseded by decision 1510 so `notifications` projects active kernel Decisions and pauses without passive digest clutter.

## Consequences

- Inline digest answers depend on the wrapper's command inbox queue; for an ended session without a live wrapper, answering resumes or opens the session.
