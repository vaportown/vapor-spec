# 1001. Link addresses are stored as metadata

## Status

proposed

## Context

The owner asked Vapor to extract the links a session accessed in its tool calls, because they make an audit trail. By default Vapor stores no session text: counts, times, model names, tool names, and fuel, with the session's words left in the client's files (decision 0102). An audit trail kept only in those files vanishes when the client removes old transcripts.

A link says what a session touched, not what was said. It can still carry a secret in its query string or name a private document.

## Decision

Normalized link addresses, canonical forge references (a pull request, issue, commit, or CI run), and project-relative file paths are stored as facts. They have their own setting, `trail.addresses`, with the values `on`, `forge-only`, and `off`. The default is `on`.

Normalization drops user information, fragments, and query strings, except a query key that identifies the object. It drops an address whole when a query key or the address's shape marks it as carrying a secret, such as a presigned download or a chat webhook, and counts it as redacted. Absolute paths are never stored: a path outside every known repository is counted, not kept.

The text around a link is content. A fact holds a pointer to it (trail event, piece, and byte offsets) and a SHA-256 of its bytes. Vapor reads the text on request from the client's file or the retained copy, and says it has expired when neither exists.

## Alternatives

- Store links only when content retention is on. Then there is no audit trail by default.
- Store the surrounding sentences too. That breaks the public promise that Vapor stores no session text by default.

## Consequences

- The public description of what Vapor stores gains one sentence: it stores the addresses of pages, pull requests, and files a session opened, changed, or mentioned, without the text around them, and a setting keeps only pull requests and files, or none.
- With `forge-only`, Vapor keeps forge references and project paths. With `off`, a link is a count by kind.
- The default waits on the owner's confirmation.
