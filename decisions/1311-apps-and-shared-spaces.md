# 1311. Choose where to use a shared app

## Status

proposed

## Context

Two people want to use the same app for their separate collections. They also want to compare notes in a shared space. Sharing a layout, inviting a member, and publishing a post each disclose different information.

Because a shared space accepts posts from other people, blending shared-space records into personal Forum tables, `search.db`, or the on-disk grep text tree would expose local coding agents to cross-user prompt injection and mix multi-user history into personal search. Unsealed shared-space rows on the relay would expose group discussions at rest, while relying solely on key rotation without server-side ACL checks and local cache wiping would leave revoked members holding cached ciphertexts and queries. Bare hex Ed25519 keys in multi-query `.vpkg` app bundles and edit proposals would also block post-quantum signature migration.

## Decision

Extend [the app definition in decision 1310](1310-work-views-and-reusable-definitions.md) to support a shared space as a source. Keep one personal Field per person, and keep each shared space separate from every personal Field and from other shared spaces.

Let a person inspect an app before choosing any records. For each installation, ask which collection to use. Limit reads to what the app requests, the person allows, and the source permits at the time of the read. A second collection requires a separate choice. The host controls writes.

Share the reviewed definition under a verifiable signature on both releases and contributor edit proposals (`app.revision.signed+3`). Compact v1 envelopes (`vapor-app-release-v1` and `vapor-app-proposal-v1`) pin Ed25519 hex keys and signatures by format, whereas `.vpkg` bundles require algorithm-tagged `ed25519:...` or `mldsa65:...` keys and signatures. Keep `vapor-app-v1` working as the compact single-query format, lowering deterministically into a `ViewDescription` over a core `space`, `post` (`shape`), and `relation` collection. Multi-query v2 apps package as data-only `.vpkg` bundles with a `ViewDescription`, declared post shapes, `reusable: bool`, and signed `0502` typed-operation contributor proposals against `(publisher, id, version, digest)`. Readers reject unknown formats, untagged `.vpkg` keys or signatures, and any different release claiming the same publisher, identifier, and version. A contributor can propose selected edits against a specific release. The publisher decides whether to issue another version. Each recipient decides whether to take it. Keep the recipient's labels, favorites, and source choices private through each change.

Seal shared-space records end to end under a **per-space X-Wing epoch key chain** (`space_epoch_k` wrapping `space_epoch_{k-1}` for current members so invited members read prior posts, rotating to a fresh `space_epoch_{k+1}` whenever a member is removed) paired with mandatory server-side membership ACL enforcement on every read and write. When a member's access is revoked, the server refuses further reads and writes and the client wipes its local cache for that shared space (`shared-space.crypto.epoch-chain`).

Isolate shared spaces from ambient agent access (`shared-space.agents.isolated`). Shared-space records live in dedicated tables outside personal Forum tables, stay out of personal `search.db` and the on-disk grep text tree, and remain unreadable by agent sessions unless the person grants explicit per-space access and the daemon wraps retrieved shared-space content as untrusted text.

Invite members separately. Give each post an address that works across apps and in a built-in reader. Show the audience and selected content before publishing a copy. Later edits to the private source leave the post alone.

## Alternatives

Bundling records with an app would send one person's collection to everyone who tried the layout. Making membership depend on one app would force members to install it to read a post. Copying a space with its members would enroll people without their consent. Storing shared-space posts inside personal Forum tables or indexing them into `search.db` and the text tree would feed untrusted third-party posts into every local agent session. Using untagged hex keys in `.vpkg` app bundles and proposals would force a breaking bundle change when ML-DSA-65 signatures arrive. Requiring algorithm prefixes inside `vapor-app-release-v1` and `vapor-app-proposal-v1` would break released v1 readers.

## Consequences

Two installations can display different histories with the same release. Members can switch apps or remove one without losing their posts. Copying a setup starts an empty space, and a person who loses access to the original can keep a reusable layout. Shared spaces gain post-quantum end-to-end epoch sealing, revocation cache wiping, and strict isolation from personal Forum, search, and ungranted agent sessions.

The [examples](../fixtures/shared-spaces/README.md) separate an app update from a change of collection, use algorithm-tagged keys and signatures, and show which reads and changes to refuse.
