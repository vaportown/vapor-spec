# 0803. New wire names beside the frozen formats, through one name map

## Status

proposed

## Context

Released hosts, apps, and plugins read today's wire formats, which fixtures pin byte for byte, and an installed daemon can be older than the command-line tool. A serialization alias helps only the reader. The cloud, the apps, plugins, and JSON command output all expose wire names. Early drafts of the seams added routes to both route versions and detected an older daemon in three different ways.

## Decision

The first route version is frozen. It gains no route, and no field is renamed in or added to a strict type. Every new route and new wire format uses glossary names and lives under the second route version. One map file lists each retired key, enum value, and route segment with its single new name, and the daemon, the cloud, and the fixture generator all read it. Converting a mapped shape to its new form and back returns the same bytes.

The new twin of every existing resource is named here. Owning seams add optional fields to those twins: a harness on the new wire is the frozen record under glossary names plus the fields routing adds, so the wire carries one harness shape. A client learns what a daemon serves only from the feature list the daemon publishes, never from a version number. Every new route is reachable through Cloud Relay wherever its frozen twin is.

## Alternatives

- **Keep the old names on the wire for good and rename only types.** Plugins, command output, and public documents would show retired names permanently.
- **Rename fields in place with aliases.** Breaks the byte pin and old readers.
- **Probe one health route, or read the daemon's version.** The first treats the new version as all or nothing while it grows seam by seam. The second ties features to version numbers that every client must know.
- **A separate harness record beside the mapped one.** Two harness forms on one wire.

## Consequences

- Two route trees exist for a while, and one conversion must be maintained, proven by a round-trip property.
- Every seam adds only to the new route version, and its routes apply the same request guard and token rule.
- An older daemon keeps serving every command it supports, and a client tells the person how to restart it when a feature is missing.
- Decision 1401 publishes the feature list at `/v1/features`, the one route the first route version gains, because a client must read the list before it knows which routes a daemon serves. The route is new and changes no frozen format's bytes. Its fields carry the daemon's version, protocol range, feature names, any pending update, and the count of live sessions, and clients gate only on the feature names.
