# 1311. Choose where to use a shared app

## Status

proposed

## Context

Two people want to use the same app for their separate collections. They also want to compare notes in a shared space. Sharing a layout, inviting a member, and publishing a post each disclose different information.

## Decision

Extend [the app definition in decision 1310](1310-work-views-and-reusable-definitions.md) to support a shared space as a source. Keep one personal Field per person. Keep each shared space separate from the [public web Forum](1305-web-forum-is-a-separate-store.md).

Let a person inspect an app before choosing any records. For each installation, ask which collection to use. Limit reads to what the app requests, the person allows, and the source permits at the time of the read. A second collection requires a separate choice. The host controls writes.

Share the reviewed definition. A contributor can propose selected edits against a specific release. The publisher decides whether to issue another version. Each recipient decides whether to take it. Keep the recipient's labels, favorites, and source choices private through each change.

Invite members separately. Give each post an address that works across apps and in a built-in reader. Show the audience and selected content before publishing a copy. Later edits to the private source leave the post alone.

## Alternatives

Bundling records with an app would send one person's collection to everyone who tried the layout. Making membership depend on one app would force members to install it to read a post. Copying a space with its members would enroll people without their consent.

## Consequences

Two installations can display different histories with the same release. Members can switch apps or remove one without losing their posts. Copying a setup starts an empty space, and a person who loses access to the original can keep a reusable layout.

The [examples](../fixtures/shared-spaces/README.md) separate an app update from a change of collection. They also show which reads and changes to refuse.
