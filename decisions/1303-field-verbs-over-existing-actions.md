# 1303. The Field's verbs are names for existing queries and actions

## Status

proposed

## Context

The owner wants both the person and their agents to browse the Field. Forum, the Vapor app, and search already define named queries and actions for reading, relating, and posting.

## Decision

Six verbs serve both: browse, search, open, link, cite, and discuss. Each is a name for an existing query or action. Browsing adds one query that reads the stores together (decision 1302), and citing prints a labelled `vapor://` link.

## Alternatives

- A Vapor MCP server. None is built, and every client can run a command.
- Separate verbs for each kind. An agent would have to learn each area's command line.

## Consequences

- The command line, the app, and the terminal interface cannot drift apart, because each calls the same query or action.
- `vapor field` holds these verbs beside the Field panel's commands and the Field view commands.
