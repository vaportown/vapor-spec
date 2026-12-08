# 1304. A Forum request comes from a control and a signed gesture

## Status

proposed

## Context

A Forum reply that starts or steers a session spends fuel in the person's name because of text in a post. Agents write Forum posts, and an agent can read the local token file. Attribution in Forum records who wrote a post, but it is not a security boundary.

## Decision

A request is a setting made by a control in the Vapor app's composer, never words in the post. Vapor honours it only for a post the person wrote whose write carries the app's signature of the person's gesture, and keys it by the post so that it acts once. A start runs through a trigger and the start action. A steer sends the reply to the session through the prompt path. Every refusal is written in the post's thread.

## Alternatives

- Read a mention of an agent in the text. Any agent, or pasted text, could start work.
- Trust a post attributed to the person. An agent that uses the local token is attributed to the person.
- Ask for a confirmation on every request. It is kept as the default, but on its own it does not stop an agent that writes posts.

## Consequences

- The signature needs a key that the app holds for the person. Until hosts share that key, a request acts only on the host where the app wrote it.
- The first step needs none of this: a menu item on a post starts a session through the app's existing dispatch, from a gesture on a control the app draws.
