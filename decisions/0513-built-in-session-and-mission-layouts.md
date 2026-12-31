# 0513. Use built-in session and mission layouts

## Status

accepted

## Context

On 2026-12-31 the owner retired the plan for people and agents to redesign Vapor as they use it. The plan covered personal Field views, generated panels, and edits to the app itself.

## Decision

Use the session rows and mission screens that ship with Vapor. An agent can answer in the conversation, but cannot attach a custom interface or change the layout. The same rule applies when a paired phone reads the conversation.

Retire the Field widget grid and canvas, personal layouts, and proposals that change Vapor’s controls. Remove agent-created apps from the tab chooser and launch requirements. Built-in tabs, authored content, and ordinary tab actions keep their own rules.

## Alternatives

Keeping a separate view editor would require another way to review, save, and update a result that an agent can put in its reply. Hiding the editor would leave those paths in the clients and the daemon.

## Consequences

Field project boards keep their decisions, notes, and file reservations. Removing the interface gives no permission to delete saved data or change access. The rules for shared components, signed packages, and selection sources continue to apply.

This decision supersedes the personal layout parts of decisions 0502, 0504, 0510, and 1804. Earlier examples describe the designs they tested.
