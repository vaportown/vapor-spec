# 1002. Link recognizers are data

## Status

proposed

## Context

A link becomes useful once Vapor knows what it points to: a pull request, issue, commit, branch, repository, review, or CI run, on which forge. Forges keep appearing, companies run self-hosted instances under their own host names, and plugins bring kinds of their own. Recognizing each in code would need a Vapor release for every new host.

## Decision

URL and text recognizers are data. Each one names a forge, the hosts it applies to, a path pattern, the kind of object, and a canonical key. They come from three sources, matched in this order: the person's own recognizer file, plugin manifests in id order, and the file built into Vapor. The first match wins.

The built-in file covers GitHub, GitLab, Bitbucket Cloud, Bitbucket Data Center, Gitea, Forgejo, Codeberg, Azure DevOps, Gerrit, and SourceHut. Radicle, Tangled, and AWS CodeCommit are recognized for repositories and commits only.

Vapor maps a self-hosted host to its forge without a network call: from the person's file, from the host names a forge CLI's local configuration lists (never its tokens), from a path marker unique to one forge, or from a host name pattern such as `gitlab.` in front of a domain.

Command recognizers stay code, one module per program (`git`, `gh`, `glab`, and others). They read an argument vector and say what a command did to an object: created it, wrote to it, or read it.

## Alternatives

- Code per forge. Every new host or kind needs a release.
- A general URL pattern library. None found covers the object kinds of forges.

## Consequences

- A test asserts that no two built-in recognizers match one address.
- A person adds a forge or a company tracker with a file, and a plugin adds kinds in its own namespace.
- Every forge object has one canonical string, so a URL, a short form such as `owner/repo#12`, and a CLI's output for the same pull request give the same reference.
