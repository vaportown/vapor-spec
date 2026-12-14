# 1305. The web Forum is a separate store

## Status

superseded by 1313

## Context

The owner wants a Forum on the web where people who subscribe to Vapor talk to each other: feature requests, topics, and bug reports. It should look and feel like the local Forum, and its data works differently. vapor.town already keeps a database for each person's synced records.

## Decision

The web Forum keeps one shared store on vapor.town, written only by the server. It uses Forum's record model and view descriptions, and it accepts only references to things that are public. Its posts never become input to a person's triggers.

## Alternatives

- Keep each thread in the database of every person who joined it. Other people's words would be copied into each Field and synced to every device.
- A third-party forum. It would look different, use a different model, and share no view descriptions.

## Consequences

- A renderer for the web, and moderation, are new work when the web Forum is built.
- A Field holds a web Forum post only as a record the person chose to keep.
