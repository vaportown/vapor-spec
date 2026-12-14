# 1009. Effort is stored on one absolute scale

## Status

proposed

## Context

Effort is how hard a model is asked to think. Clients name it differently: Claude Code and Codex record named levels per call or per turn, Antigravity puts the level in the model id, and some clients set a thinking budget in tokens. Models also offer different numbers of levels, so one name can sit at the top of one model's range and in the middle of another's.

## Decision

Vapor stores effort as a step on the router's seven-step absolute scale: `minimal`, `low`, `medium`, `high`, `xhigh`, `max`, and `persistent` are steps 1 to 7, the same on every model. Thinking turned off is step 0. An effort Vapor cannot observe is null, never a default. A token budget maps to a step through the model catalog (decision 1007). Codex's `ultra` level is marked parallel under ultra mode rather than an eighth effort step (decision 0407). A turn's effort is the highest step among its main-lane calls, marked mixed when they differ. Every wrapped session exports `VAPOR_SESSION_ID` as its sole session-identity environment variable (decisions 0100, 0110, and 0805), dropping legacy `VAPOR_AGENT_SESSION_ID` so trail adapters, effort attribution, and session commands join on one identifier.

Beside the stored step, the read contract also gives `levels`, the number of effort levels the model offers, and `level`, the observed effort's position among them. Both are computed from the step and the catalog, so a surface can draw effort relative to the model without a second stored value.

## Alternatives

- Store effort relative to each model's range. Then `high` would mean different things on two marks drawn side by side, and the router could not compare offers.

## Consequences

- Effort compares across models and providers, and the router reads the same scale.
- A surface that draws effort per model uses `level` and `levels`, and both come from one stored step.
