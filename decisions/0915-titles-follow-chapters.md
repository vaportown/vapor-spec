# 0915. Give the session the title of its current chapter

## Status

proposed

## Context

A title based on the first prompt loses its meaning when the objective changes. An editable title can hide a poor summary indefinitely. Decision 0913 already groups turns by objective and binds the digest to an input revision.

## Decision

Name the chapter by the goal in a few words. Explain decisions, progress, and unresolved work in its summary. Report the last result once, below it. A separate activity line uses observable events while the next turn runs. A pending approval keeps its original question and choices.

On the first finished turn, open the chapter. On a new objective, the same authorized call closes the previous chapter and opens its successor. The old chapter can be finalized only from material that belonged to it. A continuing turn updates the running summary in place. Validate both sides and their source revisions before applying either. Keep one title and one summary per chapter. A retry against a changed predecessor must recompute. A correction to an earlier turn invalidates dependent text until it can be rebuilt. A harness switch alone leaves chapter membership intact.

While waiting, keep the permitted original readable in its own slot. Any provisional title captured from terminal `OSC 0` or `OSC 2` escape sequences or derived from a first-prompt fallback while a chapter title is pending or unavailable must be stripped of control characters and client wrapper prefixes, length-bounded, and scrubbed of secrets before being stored or synced. If the text is private on this surface, use a status label. If no call is authorized, leave the scrubbed fallback in place without an indefinite animation. Announce the result once and preserve reading position, selection, and keyboard focus. The visual transition may sweep across the lines without changing individual characters. Respect reduced motion and keep terminal updates atomic.

## Alternatives

A renamed session needs an editor and rules for conflicts with future summaries. A title for the entire session makes a recent change of direction hard to spot. Replacing individual characters while someone reads creates intermediate words and unstable screen reader output.

## Consequences

This replaces the manual exception in decision 0907 and the title exception to sync in decision 1609. Keep the title and pin fields readable by released clients. Use the neutral title and an inactive flag for every synced session, even a queued legacy change. Ignore older title edits on receipt. Transferring the session's state must never transfer its summary text. A person can name a kept mission and edit their own notes. Keep pins, order, and archive state separate from title generation, removing the title field from marks and the rename action from session menus. This narrows decisions 1100, 1102, and 1606. Previous titles never become a searchable revision archive. Summary text follows the source's access, retention, and deletion rules. A short title does not confer permission to read a trail.
