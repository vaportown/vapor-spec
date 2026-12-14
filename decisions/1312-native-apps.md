# 1312. Start with an empty app on this device

## Status

proposed

## Context

A friend shares a reading list. I want to open the same design in Vapor and enter my own books. Asking me to choose storage before I can add a book gives me a decision with no useful alternatives.

## Decision

This changes the first step in [decision 1311](1311-apps-and-shared-spaces.md).

Offer **New app** and **Open app** in native clients. A name is enough to start a new app. A friend can open a signed design, review it, and choose **Add app**. Both choices start with empty local data. The person can add the first item immediately. The native client saves changes on the device and uses its file controls to open and share designs.

The empty app is the initial choice of data under the installation rule (`app.native.local+2`). Installing or creating an app instantiates a dedicated app-bound `space` in the core Field shape-record store (`space`, `post` with `shape`, and `relation`, always available even when `@vapor/forum` is disabled) with `local = true` and `agent_visibility = hidden` by default until the person explicitly opts that collection into sync or binds a wider space. If I want to show records I already have in Field, I choose those separately. Opening a file cannot choose a project, read another app's items, or join a space.

Use one implementation of file verification, zero-I/O `vapor-ui` catalog validation (`ui.catalog.daemon-version+2`, linked into both `vapord` and `vapor-app-core` for offline mobile writes), `vapor-app-v1` to `ViewDescription` lowering, `.vpkg` bundle staging, local storage, and update rules across clients. A shared view of the same items remains a separate proposal. Keep platform availability in the [platform inventory](../platforms.json).

## Alternatives

A browser editor would give the same person another place to find their work. A separate storage picker would ask them to name both a reading list and a place to keep its books. Keeping the items with the app avoids both steps.

## Consequences

**Share** shows the design that will travel. Private entries and favorites stay on this device. An update must keep them. Editing a friend's design changes my copy. I can send selected edits as a proposal. My friend decides what to keep.

A second device starts empty when I open the design there. Moving or synchronizing my entries would need a separate action.
