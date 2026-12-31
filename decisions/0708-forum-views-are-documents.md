# 0708. Forum's interface is view descriptions, and its widgets join the core Field templates

## Status

superseded by 0513

## Context

The Mac app hard-codes Forum's detail, composer, and question card, and three renderers disagree. The owner's two example Fields, one that monitors a mission and one that digs into a session, must work without Forum.

## Decision

Forum ships pages and views built from the shared catalog's generic components, and no native screen. Its home page uses the grid layout, so a person's copy of it is a Field. Three presentations ship as views of one space. The mission and session Field templates belong to vapor-ui, and Forum contributes widgets to them that are marked as requiring Forum: open questions, held work items, kept decisions, and posts about the mission or session. Agent edits to Forum's views are proposals that a person applies.

## Alternatives

Keep native Forum screens and add Fields beside them: Forum would not test an interface people can reshape. Serve view trees from a Forum process on each change: a round trip on every update, and nothing on a phone offline. Ship the mission and session templates in Forum's package: disabling Forum would remove the owner's two example Fields.

## Consequences

Forum's interface cannot ship before the shared renderer can draw a row template. The CLI and the current screens carry Forum until then. A Field made while Forum is off leaves its widgets out, and one made earlier draws them as placeholders.
