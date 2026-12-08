# 1105. An agent arranges Field tabs live

## Status

proposed

## Context

Beside each session the Mac app shows a Field panel with tabs: a pinned Forum tab for the session's projects, Forum views, Fields the person owns, and the session's own reports. The owner wants the session's agent to open, focus, and close these tabs and to choose whether the panel is open. Decision 0503 makes every agent edit of a view a proposal the person must accept, which would put a prompt in front of each tab.

## Decision

The arrangement of the panel and its tabs is a separate record per session or mission, with its own commands, and it is not a view description. An agent changes it live through `vapor field tab` and `vapor field panel`, identified by its session token (decision 0304), within fixed limits and under the rules of decision 1106. What a tab shows stays under the view rules of decision 0503, so an action bound inside a view still needs the person's gesture.

Each command prints one line naming its result, including refusals, so the agent learns when the person has taken over.

## Alternatives

- Make tabs part of a view description and accept proposals. The person would approve every tab, which defeats an agent arranging the Field.
- An MCP tool. Vapor has no MCP server, and every client can run a command.
- Agents emit events that the app interprets. Nothing would reply to the agent, so it could not learn that the person said no.

## Consequences

- An agent can show a page the person did not ask for. Its limits cap this: six agent tabs at once, 12 operations a minute, and only its own session, shipped Forum pages, views the person owns, and its own reports.
- A session token can arrange only its own session's panel.
