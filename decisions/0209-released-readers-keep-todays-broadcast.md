# 0209. Released readers keep today's broadcast

## Status

proposed

## Context

Version 1 wire JSON is pinned byte for byte by fixtures, released hosts are replayed in CI, and the iOS app reads shared fixtures. Released plugins receive each pool event as it happens, at most once. Some of those payloads carry the dispatched prompt and working folder, and the event log never holds prompt text.

## Decision

Everything new is served under `/v2` with glossary names, and apps and command-line tools discover it through the feature list. Version 1 routes, types, and fixtures do not change. The version 1 socket and plugins with flat manifests stay on today's live broadcast, called at the moment of the change, with today's bytes and at-most-once delivery. Each dispatch also writes a firing row, so released plugins appear in the trigger list and its "why" view.

## Alternatives

- Render version 1 payloads from the log. It needs prompt text in the log, against Vapor Trail's public promise.
- Join log events to live session records at dispatch time. The bytes change when the record changed in between, and a removed session has no record.
- Move released plugins to cursor delivery. A plugin can then run twice after a crash, which no released plugin expects.
- Add fields to version 1 types. It carries retired names into every new format.

## Consequences

Two dispatch paths and two route families exist until version 1 retires. A fixture test pins one payload per pool event variant, the prompt included, before and after each change.
