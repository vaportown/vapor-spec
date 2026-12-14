# 0204. Webhooks on loopback, then through the relay

## Status

proposed

## Context

The owner asks for local webhook listeners. A laptop sleeps, has no public address, and exposes loopback ports to every web page its browser opens. An event that comes from outside the machine is untrusted input that may reach an agent.

## Decision

Each listener is a stored endpoint with an unguessable id on the daemon's existing loopback listener. A request must pass the page guard that every new route applies, carry the endpoint's token or a valid signature (Standard Webhooks, GitHub, Stripe, a stated HMAC, or a plugin verifier), fit the size limit, and pass a replay check on signed timestamps. Repeated failed proofs are rate limited and reported. The listener answers success only after the event is stored with full durability. Secrets stay in the operating system's secret store.

For senders on the internet, the relay holds an endpoint that stores each request encrypted to the host's public key and forwards it over the host's existing outbound connection when the host is connected. The host verifies the signature with a secret that only it holds.

An event carries no authority: a trigger's action runs with what the trigger's owner may do. External webhook and event payloads are stored as quota- and TTL-bounded artifacts passed strictly by reference (`payload_ref`), never interpolated into prompt templates (`trigger.external.payload-opt-in`), and reach an agent marked as outside content only when the session reads that reference under its own grant (`rule.deliver.event-by-reference`).

## Alternatives

- Listen on a public interface. It puts the daemon on the network.
- A tunnel service as the main path. It adds a third party and still loses requests while the machine sleeps.
- Verify signatures at the relay. It puts signing secrets in the cloud.

## Consequences

Internet webhooks need a vapor.town sign-in and a paired host. The relay gains storage, limits, and one frame kind. A sender whose retry window is shorter than the machine's sleep is covered only through the relay. A tunnel to the loopback listener stays possible for development, with a signature verifier required.
