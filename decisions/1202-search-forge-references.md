# 1202. Forum posts refer to pull requests and projects

## Status

proposed

## Context

A forge is a code host such as GitHub or GitLab, where pull requests, issues, and commits live. Today Forum turns only `vapor://` links in a post's body into relations. A post that links a pull request cannot be found by that pull request, and `vapor#108` and the full URL of the same pull request do not match each other as text. Nothing ties a post written outside a project's space to that project either.

## Decision

Forum gains a reference kind, `forge/…`, whose text is the normalized forge key that Vapor Trail already derives for links (decision 1002). The pull request page, its files tab, and a comment anchor on it all reduce to one string, the same on every host.

When a post is added or edited, every link in its body that the forge recognizers match becomes a `mention` relation to that reference, in the same transaction, as a `vapor://` link does today. A post written from a session in any space other than a project's space gets an `about project/…` relation to the session's project. A post in a project's space needs no relation, because its space names the project.

## Alternatives

- Leave posts as they are and match URLs as text. The short form and the full URL of one pull request would never meet.
- Keep a table of forge items in Forum. That copies forge data Forum does not own, against decision 0701.

## Consequences

- Forum depends on the forge recognizers, which are a pure function of the link.
- Relation ids stay derived from their content, so the person's devices agree on them without coordination.
- A search for a pull request finds the posts that link it in any form.
