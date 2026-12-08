# 0208. Plugin code runs out of process

## Status

proposed

## Context

Today's TypeScript view plugins run in an interpreter inside the Mac app. Vapor Forum is the testbed for a plugin with its own interface, and it must work on the phone, offline, where no second process can host plugin code. Forum is a package of declarations: tables, queries, actions, and views.

## Decision

No plugin code runs in the daemon, in a Vapor app, or on the phone. Code runs in one of two places: the plugin sandbox, for process, worker, and MCP plugins, or the lens host, a sandboxed child process of the daemon with no file, network, process, or credential access, for view functions. A package with no code declares triggers, records, and views as data.

Any plugin may declare record tables, queries, and actions under its own namespace. The core's record engine, which is part of Vapor and holds no plugin's name, runs those declarations on the host and on the phone. Forum is such a package, and it uses only what every plugin can use.

## Alternatives

- A built-in tier compiled into Vapor for its own plugins. Forum would prove nothing about what other plugins can do, and the isolation rule would need a standing exception.
- View functions inside the app's process. A fault or a slow function lands in the app, and the phone could not run them.
- Forum as a worker on the host only. The phone could not apply Forum operations offline.

## Consequences

The isolation rule has no exception. A view function costs a message to the lens host, so apps read lens results as data. A test package that holds no Forum name exercises every record capability Forum uses.
