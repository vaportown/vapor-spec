# 1003. Requests to a forge are opt-in

## Status

proposed

## Context

Most facts come from the session itself and need no network. One does not: the files a pull request changed, when the session pushed to a pull request it did not edit locally, as in a review or a rebase. Only the forge knows those files, and asking it uses the person's forge identity.

## Decision

Forge requests are off by default. The person turns them on per forge host.

When on, the daemon asks through the forge's own CLI that the person already signed in to (`gh`, `glab`, `tea`, `az`, or `hut`), run as a subprocess with an argument vector. Vapor never reads, copies, or stores a forge token. It asks only about pull requests the session created or pushed to, once per pull request head, after the turn that pushed ends. It never asks about a pull request that was only read or mentioned.

Each answer is appended to the trail as a trail event that Vapor writes, so facts built from it recompute the same way on any host (decision 1000). Requests are capped at 200 per forge host per day and pause when the forge's rate limit headers say so. Without a network, a request waits in a queue. Without a signed-in CLI, the fact is marked unavailable with its reason in `vapor trail doctor`.

## Alternatives

- Always on. That is background use of the person's forge identity without consent.
- Tokens held by Vapor. That is a credential store Vapor must not have.

## Consequences

- Most secondary paths (decision 1006) come from the session's own edits.
- A busy day of 50 pull requests uses about 100 requests, well inside GitHub's limit of 5,000 an hour.
- Titles and states fetched for display expire after seven days and never enter a trail.
