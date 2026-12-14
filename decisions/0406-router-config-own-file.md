# 0406. Routing has its own configuration file, and earlier files are read, never written

## Status

superseded by 1803

## Context

Three mechanisms are called routing today, with two configuration files and a route named for routing that reports terminal placement. The placement file is read by released daemons that reject unknown keys. The earlier model-routing file lists more families for taste work than the owner's tasteful set, and a person may have edited it. An installed daemon can be older than the CLI.

## Decision

- Routing is the router. Placement is the terminal placement rules. Harness selection is the router's last stage.
- The router's configuration is a new file. The placement file keeps its name, and released daemons never meet a key they do not know.
- With no routing file, the owner's three model sets are the defaults. An earlier model-routing file that a person customised only reorders families inside each set; families it adds become suggestions the person may accept. The earlier file is never written.
- A write is validated and saved only when the configuration has not changed since the writer read it.

## Alternatives

- **One merged file.** An older daemon rejects the unknown keys and falls back to defaults for the whole file.
- **Seed the sets from the earlier file.** It breaks the owner's sets on every machine with the default file.
- **Keep the earlier file in step with each write.** It overwrites a person's file with a lossy copy.

## Consequences

- A downgraded daemon routes by the earlier file as it last was, not by later edits.
- The old file and route names stay as aliases for as long as released hosts and plugins use them.
