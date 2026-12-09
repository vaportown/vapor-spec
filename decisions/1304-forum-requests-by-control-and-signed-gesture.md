# 1304. A Forum request comes from a control and a signed gesture

## Status

proposed

## Context

A Forum reply that starts or steers a session spends fuel in the person's name because of text in a post. Agents write Forum posts, and an agent can read the local token file. Attribution in Forum records who wrote a post, but it is not a security boundary.

## Decision

A work request is a setting made with a control the Vapor app draws, never words in the post. Vapor honours it only for a post the person wrote whose write carries a signature, made at the person's gesture by a key the app registered with this host's daemon, over the post's id, its work request, the host it names, and a digest of its text. Vapor acts on each work request once. One that arrives by sync is acted on only by the host it names, and an edit to the post's text after signing voids it. A start runs through a trigger and the start action. A steer sends the reply to the session through the prompt path. Every refusal is written in the post's thread.

## Alternatives

- Read a mention of an agent in the text. Any agent, or pasted text, could start work.
- Trust a post attributed to the person. An agent that uses the local token is attributed to the person.
- Ask for a confirmation on every work request. It is kept as the default, but on its own it does not stop an agent that writes posts.

## Consequences

- The signature needs a key that the app registers with each host's daemon and that agents cannot read. Until this spec states how that key is kept from agents, nothing starts automatically from a work request, and the only path is a menu item on a post that starts a session through the app's existing dispatch, which the daemon attributes and cannot prove.
- A work request names the host that acts on it, so a synced copy cannot start work on a second host.
