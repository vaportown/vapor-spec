# 0403. A stored routing decision keeps what was possible, not only what was chosen

## Status

proposed

## Context

The owner wants routing decisions stored as part of the trail, so they can combine with other trail data to improve routing. A stored choice alone cannot be judged: a choice is good or bad only against what else was possible. Replaying logged agent sessions with another model swapped in does not predict outcomes. Vapor Trail publicly promises that it stores no prompt text by default, and a plan note is built from the prompt.

## Decision

Each decision is one stored routing decision in the trail. Besides the grades and the choice, it holds the input features (prompt hash and size, project, attachments), each grade's distribution over levels and its confidence, the grader and the rubric version, every considered offer with its reason, the rule that fired, the thresholds and a hash of the configuration, the fixed choices and what the router would have chosen without them, whether the choice was randomized and with what probability, who asked, and the fallback order.

The record never holds prompt text. The plan note is text derived from the prompt: at the default content setting the record keeps it as a hash and a length, and keeps the text only when the person turns content retention on. A plan note built from the template can still be checked against its record at the default setting.

## Alternatives

- **Store the choice only.** Unusable for learning or for judging a policy change.
- **Store the prompt.** Breaks the public promise.
- **Keep routing decisions in a table of the router's own.** The trail export would lack them, against the owner's "as part of the Trail".

## Consequences

- A record of a few kilobytes per decision.
- The record serves three uses: checking the grader against labels, replaying decisions against a changed policy, and estimating from randomized choices. Exploration can start later without a schema change.
- Only a model grader's free-text reasons are lost at the default content setting.
