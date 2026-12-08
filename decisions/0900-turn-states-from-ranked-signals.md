# 0900. Turn states come from ranked signals

## Status

proposed

## Context

A person looking at a list of sessions first wants to know which ones are working and which have stopped. Vapor learns this from several sources that disagree in time: client hooks, the status escape sequences some clients write to the terminal, the reader that spots approval requests on the screen, the screen classifier, the client's own transcript, and timing alone. Today Vapor reads mostly the screen, which misses questions and plans. No transcript records a permission prompt that is still open, so the transcript alone misses pending approvals.

## Decision

One state machine in the core library gives each session an activity: `working`, `paused`, `ready`, `ended`, or `unknown`. A paused turn names one of eleven pause kinds, such as `permission`, `question`, `plan`, `limit`, `error`, or `interrupted`, and the pause kind says whether it needs you.

Every signal carries one of four described levels:

- `declared`: the client said so through its own protocol, such as a hook or a status escape sequence.
- `recorded`: the client's transcript says so.
- `observed`: the screen classifier or the approval reader saw it.
- `inferred`: timing only, such as silence or a dead process.

The highest level wins, and on a tie the newest signal wins. A lower level never ends a pause that a higher level opened. An inferred signal can make a session `unknown` or lost, never needs you. Pause kinds that the released wire has no word for travel in a new string field beside the closed enum of version 1.

## Alternatives

- Read the transcript only. It misses pending permission prompts, which no transcript records.
- Read the screen only, as today. It cannot see questions or plans.
- Add new variants to the released attention enum. The Mac app decodes a closed set and would fail on a new value.

## Consequences

- Claude Code hooks are installed only through the merged settings of the launch plan (decision 0405).
- The token Vapor gives each session gains one narrow permission: it may send hook reports and nothing else new.
- Each pause writes one interval row with no text, which active time subtracts (decision 1011).
