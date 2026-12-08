# 0108. The Python meter and its commands retire in stages

## Status

superseded by 0109

## Context

Vapor Trail's Python index holds metering rules that are expensive to rebuild, and several components read the same client files in different ways. Mission budgets depend on the settled figures. The Python command line already owns several verbs, such as `show`, `list`, `export`, and `fuel`, with their own arguments, and scripts and agents call them today, including against daemons that predate the new trail routes.

## Decision

Adapters in the daemon's workspace become the only readers of native session files. Until they take over, one setting names the meter that settles fuel: the Python meter, a shadow stage where both run and differences are recorded, or the new meter. The setting moves only after the new meter reproduces the Python meter's exports on shared fixtures and agrees on live mission runs, apart from differences that are listed, each with a fixture. Both meters price from one rate table, compared in CI.

Verbs that only the new command line has run natively. A shared verb runs natively only when its first argument is a trail id and the daemon serves the trail routes. Every other form passes to the Python command unchanged until a later stage flips the default, and a CI test replays every documented Python form. A new verb that needs routes the daemon lacks names the daemon's version and stops.

## Alternatives

- Rewrite the meter and switch at once. There is no evidence of parity, and mission budgets ride on it.
- Keep Python as the meter and add a separate content reader beside it. Two parsers of the same files, indefinitely.
- Embed Python in the daemon. A runtime dependency that a phone and a small daemon cannot carry.
- Give every native verb a new name until the switch. Safe, and it forces a second rename later.

## Consequences

Two meters run side by side for a while, and one setting says which one settles. The rule that only adapters read native formats names the settling meter as its one standing exception. Scripts that call the Python forms keep working until the last stage.
