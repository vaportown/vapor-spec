# 1614. Every started session has a permission mode

## Status

proposed

## Context

A session Vapor starts on a mission's behalf runs while no person may be watching. Harnesses differ in how they ask before acting, and some offer a flag that removes every check. The owner approved a required permission mode on child-session templates, with a prompt nobody answers becoming a question to the person.

## Decision

- Vapor names three client launch modes, narrowest first: `ask`, `reviewed`, and `full auto`. Every child-session template states one, or an ordered list that only narrows. A session the person starts themselves keeps the harness's own settings (`person-default`, adding no client permission flag). These client launch modes stay orthogonal to Vapor's wrapper `--approvals` setting (`auto`, `review`, or `person`, decisions 0409 and 1801), which governs how the wrapper handles prompts that the client still raises.
- A mode is never widened. A mode the harness does not offer or does not enter is refused, unless the template's own list names a narrower next mode, which is then recorded and shown with a notice. A relaunch keeps the recorded mode and the mission's current grant.
- No Vapor mode maps to a flag that removes every check. Such a flag is reachable only through the person's own harness settings.
- A mode wider than the grants is refused at save and at start, a mission's change to itself never widens a child's mode without the person, and a session started at another's request is capped at its asker's mode and at reviewed.
- An unanswered permission prompt becomes a question to the person. No default, deadline, or automatic answer the person did not grant approves it.

## Alternatives

- Inheriting the person's harness settings for every session: a mission's session would run with whatever the person last chose, possibly with every check removed.
- Substituting the nearest mode the harness has: the session would run under rules nobody chose.

## Consequences

- Some starts are refused on hosts whose harness lacks a mode, and placement says which capability is missing.
