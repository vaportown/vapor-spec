# 0004. Words for people, hosts, and the relay

## Status

proposed

## Context

The seam designs used "owner" for two things: the person who rules on this spec, and the person a mission, Field, or trigger belongs to. They used "machine", "host", and "device" for the one computer that runs a Vapor daemon, and "Cloud Relay", "the relay", and "relaying of trail content" for vapor.town's forwarder and its content setting. A statement that names one of these in two ways cannot be checked against the other statements.

## Decision

- **Person.** The human who uses Vapor on their hosts. A record belongs to a person, and statements say "the person" or "the person it belongs to". "The owner" means only the person who rules on the spec, as in `source: owner`.
- **Host.** One machine that runs a Vapor daemon, with its own host id. Statements about what is unique on one computer, or what may leave it, say "host". "Machine" stays usable in prose and in the owner's quotes. "Device" means a phone, tablet, or computer that a person signs in on, which may not run a daemon.
- **Relay.** The service on vapor.town that forwards requests and live data between a host and a person's other devices. Statements say "the relay".
- **Trail content relay.** The setting that lets session content and data classed as content pass through the relay. Statements say "while trail content relay is on".

## Alternatives

- **Keep "owner" for both senses and rely on context.** A reader of `source: owner` and of "until its owner changes it" in the same file cannot tell which person decides.
- **Use "machine" everywhere.** The trail id, Forum references, and the mission store already say "host id", so "host" matches the data.
- **"User" for the person.** The style rules prefer "person" for a human, and "user" also names an operating system account.

## Consequences

- Statements that said "its owner" for a record now say "the person". Field, trigger, and mission statements read the same way.
- Statements that said "the machine" for the daemon's computer now say "the host".
- The relay and its content setting each have one name, so the data class rules and the relay rules can cite one another.
