# 1112. Panel sizes stay on the device

## Status

proposed

## Context

The Mac app's main window splits into the grid, the session panel, and the Field panel, and every divider drags. The owner wants panel sizes remembered for each session view.

## Decision

The app stores divider positions as fractions, per layout mode, per session or mission, on the device. A session with no stored sizes takes the sizes the person set most recently anywhere. Grid density and answer drafts follow the same rule: they stay on the device and never sync.

## Alternatives

- Sync sizes to the person's other devices. A split chosen on a large display misfits a laptop.
- One global size. It loses the memory per session that the owner asked for.

## Consequences

- A new device starts from equal splits.
- Synced interface records carry no sizes. The only colour override is per project (decision 1108), not per session.
