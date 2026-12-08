# 0807. Old names keep working, and new names have one owner

## Status

proposed

## Context

Old command forms are embedded in prompts, ejected plugin scripts, installer text, and people's shell setups. Configuration types reject unknown keys, and an installed daemon can be older than the command-line tool. Released plugins name today's events, capabilities, and decision points. Today a plugin that names an unknown event never fires and nothing says so.

## Decision

Retired commands, flags, configuration keys, and environment variables keep working with the same behaviour as their replacements, with no end date. They are hidden from help, and an old form prints one hint on a terminal and nothing otherwise. A configuration file that an older daemon reads gains no new key: new keys go in new files.

Plugin names are defined once, in the event registry and its alias table. A manifest that names retired events, capabilities, or decision points keeps receiving the same events and requests with the same payloads. A manifest that names an event that is neither registered nor an alias is reported when the plugin loads.

## Alternatives

- **A removal date for old forms.** It saves a small table and breaks unattended scripts.
- **A warning on every use.** It pollutes output that agents parse.
- **Write the new configuration key after checking the daemon's version.** A file outlives the daemon that was running when it was written.
- **A second set of renamed plugin names in this seam.** A plugin author would meet three spellings of one event.

## Consequences

- The alias table is permanent and lives in a compatibility module.
- New configuration keys wait for new files.
- A plugin that names nothing known stops failing in silence.
