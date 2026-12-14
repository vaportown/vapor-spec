# 0706. Forum's package is data, run by a generic record engine

## Status

superseded by 1808

## Context

Forum is the first-party testbed for a plugin with an interface people can reshape, so it must use nothing another plugin cannot. The phone runs no plugin process, its replica applies writes offline, and no plugin code runs in the daemon or in the iOS app.

## Decision

Forum's package holds only data and runs no code. Storage, validation, merge, queries, actions, events, and the needs-you rule come from a generic record engine in the core, compiled into the daemon and into the app core the phone links. Any plugin's manifest can declare the same twelve capabilities under a records scope, and a probe package that names nothing of Forum runs every engine test. Vapor ships Forum's package and enables it at install, and a person can disable it. The one crate outside the package that names Forum serves released apps and adds no capability.

## Alternatives

A built-in tier whose handlers are compiled in for first-party plugins only: Forum would prove nothing about what other plugins can do, and the plugin seam would need a standing exception to its isolation rule. A standalone process with its own CLI: it cannot run on a phone and needs a second writer for the store's clock. Forum as core daemon code with no declaration: it proves nothing about the seam.

## Consequences

The core gains a record engine that must stay free of Forum's names, enforced by a name count that may only fall and by the probe package. Sessions, missions, triggers, and needs you keep working with Forum disabled. Another plugin can build on Forum's records with shapes and grants, or declare tables of its own through the same engine.
