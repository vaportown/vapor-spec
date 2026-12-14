# 1605. Questions written as a list start a group

## Status

proposed

## Context

A person may ask about several things at once and want related sessions that can see and use each other.

## Decision

A prompt with two to eight list items is offered as one mission with a session per item, split without a model and shown before it is sent. Its sessions read or prompt each other only through grants of their mission, a prompt between sessions arrives only at the receiver's turn boundary and is labelled as from a session, and the answers are shown with their questions. No combining session starts unless the person asks or the definition says so. Any timer armed through the mission command vocabulary (`timer.set@1`) is one-shot; recurring schedules live exclusively on declarative `MissionSchedule` entries (decision 1707).

## Alternatives

- A model splits free text into questions: a call before every send, and it may split what the person meant as one.
- Always combine the answers: spends fuel the person may not want.
- Ambient sharing between sessions: sessions see each other only by grant.

## Consequences

- Free-text prompts with several questions stay one session unless written as a list.
