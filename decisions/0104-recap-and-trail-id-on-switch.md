# 0104. A switch hands over the trail id and a recap

## Status

proposed

## Context

The owner names the trail id as a compact way to pass context between harnesses at a switch. Today context moves in a file of recent text turns, taken by extractors that keep Vapor's own injected text and never delete the file. Some target clients cannot run a command at once: managed harnesses allow no extra arguments, and a sandbox or an approval prompt can sit in front of any command. Where the client can fork its own native session for a model change, the fork carries full context.

## Decision

When context is carried by the trail, Vapor hands the new harness the trail id and a recap. A recap is a deterministic rendering of the trail for an agent to read, built to a size budget for the target provider: the session's facts, the newest plan note, the open prompt, recent turns with the person's prompts verbatim, files changed, open questions, recorded units of work, and the commands that return any turn in full. It leaves out reasoning, injected context, and Vapor's own text other than the newest plan note, and secrets are redacted. The recap also goes into a file beside the id, which Vapor deletes after the new harness's first turn or within a day. A fork gets no recap. Any harness that holds a trail id can print the recap through the CLI.

## Alternatives

- Pass only the trail id. It fails where the new client cannot run a command at once.
- Pass the whole trail. It is far too large, and reasoning cannot move between vendors.
- Write a native session in the target client's format so it resumes as if it had been there. Worth a later trial between two harnesses of one client, and lossy across clients, as the existing tools document.

## Consequences

A switch by trail costs one recap, a few thousand tokens. Whole-transcript copies stop crossing clients. The recap does not pretend to be the conversation: it is a summary with exact pointers back.
