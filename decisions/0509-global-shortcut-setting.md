# 0509. The global shortcut is a stored setting with a visible failure

## Status

proposed

## Context

Command-Shift-V opens Vapor from the menu bar. The binding is compiled into the app, and when registration fails the app removes its handler and reports nothing. The owner asks that Settings let a person change the binding.

## Decision

The binding is stored in the Mac app's preferences: a key code, modifiers, and a display string, or an explicit "none". The app registers from the stored binding and rebinds without a restart. Settings shows a shortcut recorder with "Restore default" and "None". When registration fails, Settings and onboarding say which shortcut failed and offer the recorder, and the menu bar item keeps opening the panel on click. The default lives in vapor-ui's key map, so onboarding copy and documentation read one value.

## Alternatives

- Store the binding in the daemon's configuration. It is a per-Mac interface binding that no other host needs.
- Adopt a shortcut library. One more dependency for one binding.

## Consequences

- A new primitive component, the shortcut recorder.
- The default is data that copy and documentation read.
