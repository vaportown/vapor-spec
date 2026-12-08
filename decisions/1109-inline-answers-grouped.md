# 1109. Inline answers to one turn go as one prompt

## Status

proposed

## Context

Vapor can find several questions for the person in one final response of a session, and each becomes a needs-you item (decision 0904). The person answers them from the menu bar as well as the session panel. A session waits for one next prompt: if each answer went alone, the first would start a turn before the rest arrived.

## Decision

Items from the same turn share a group and draw together, numbered. The person's answers are held until they press Send. Then every answer in the group goes in one request to the `prompt` answer path, which types one prompt into the session that quotes each question and its answer in order (decision 0906). While the session is working, the prompt queues and is sent when the turn ends.

A declared approval request is not grouped. It answers alone, at once, through the client's own approval path (decision 0409).

The person's typed text and choices stay on the device as a draft until the daemon confirms delivery. A request whose result is uncertain is resent only with its original request id, and only after reading the record shows it still open.

## Alternatives

- Send each answer at once. The agent gets several prompts, and the first starts a turn before the rest arrive.
- Answer only in the session panel. The menu bar is where a person away from the main window answers.

## Consequences

- Answers depend on a channel from the daemon that types a prompt into a session, built with the notification records of decision 0206.
- An uncertain delivery can never produce two answers.
- Drafts are never synced and are deleted 7 days after their record resolves.
