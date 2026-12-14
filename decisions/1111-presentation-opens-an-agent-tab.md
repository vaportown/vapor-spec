# 1111. A presentation opens an agent tab in the Field

## Status

proposed

## Context

An agent shows the person a web page with `vapor present <url>`, the only way an agent shows a URL. An agent presents things as part of its response, without the person clicking each time. The Field panel already has rules for tabs an agent opens (decisions 1105 and 1106).

## Decision

When the daemon records a presentation, it applies one agent `open` of a tab in the presenting session's Field: kind `web` for a public page, or `browser` for a page in a Vapor Browser profile. That open goes through every agent limit and every rule by which the person's arrangement wins. When the open is refused, the presentation stays recorded, and its item in the session timeline offers "Show in Field" to the person.

Tab content of any kind gets reports from the app: its size, whether it is visible, and whether it holds keyboard focus. The app publishes the shortcuts it keeps for itself while a page has focus, so the page receives every other key. Every `web` and `browser` Field panel tab renders inside unmistakable fixed native host chrome displaying the current origin and, for `browser` tabs, the active Vapor Browser profile (`field.tab.origin-chrome`, decision 0504); presented page content and view descriptions cannot hide, spoof, or draw over that host header.

## Alternatives

- Wait for the person every time. Presenting as part of a response would need a click each time.
- A URL argument on `vapor field tab open`. It would give two verbs for one intent, and one of them would skip the checks `vapor present` makes on the URL.

## Consequences

- A presentation counts against the agent's six tabs. `vapor present` prints a refusal, so the agent can close one of its tabs.
- A tab never stores a URL. It refers to the presentation, which holds the address.
