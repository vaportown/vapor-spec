# 0914. Run repeatable model work as a system mission

## Status

proposed

## Context

Pooled provider execution still needs a qualified host runner. Replay uses synthetic inputs. A digest of a finished turn and a title for a chapter are short, repeatable jobs. Both have an input revision, a purpose, an expected result, and a cost. A login probe answers a different question. An approval judge can influence what a live session may do. Giving all three the same dispatch policy would change the cost, privacy, and authority of existing features.

### Current launch paths

| Path at the audited revision | What runs | Treatment |
| --- | --- | --- |
| [Approval wrapper](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor/src/swap.rs#L2268) and [judge runner](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/judge.rs#L126) | A pooled Claude print call reads the prepared request. The runner selects a ready login, disables tools and session persistence, starts in a private directory, and times out. Its default model is Opus. | Preserve the qualified judge and existing fallback. A cheaper model needs separate isolation and approval-quality evidence. |
| [Claude usage](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/claude_usage.rs#L265) and [Antigravity usage](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapord/src/probe.rs#L572) | The daemon asks each client for a quota report. Claude uses a print-mode slash command. | Operational readings. Preserve their polling and provider-specific checks. |
| [Model discovery](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/mission_routing.rs#L416) and [managed Codex](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/managed_codex.rs) | Claude checks identity and sends a zero-turn initialize request. Codex lists models through its bridge or app server. Antigravity runs its models command. Client maintenance can run a version or update command. | Catalog and maintenance operations. Route eligibility may read the catalog. |
| [Codex account RPC](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/codex_rpc.rs), [Claude login](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapor-providers/src/claude_login.rs), and [Antigravity login observation](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/crates/vapord/src/agy_login.rs) | Account identity, enrollment, usage/reset reads, and explicit reset claims use provider-specific authority. | Keep account checks and any authorized reset claim in their existing control paths. |
| [Local app inference](https://github.com/vaportown/vapor-mac/blob/7c9b79a87dcfc2f3a47885d42f3b4dff68bea7da/Sources/VaporML/LocalLLMRouter.swift#L144) and [native app commands](https://github.com/vaportown/vapor-mac/blob/7c9b79a87dcfc2f3a47885d42f3b4dff68bea7da/Sources/VaporApp/PoolStore.swift#L2039) | Decisions, completions, and embeddings use a local model or loopback worker. App subprocesses call the daemon or open and close a sign-in handoff. | Keep local inference available under its own data policy. Starting an app subprocess alone does not incur subscription Fuel. |
| [Trail chapter reader](https://github.com/vaportown/vapor-trail/blob/9509882804909b083924080b01d0acb2b942cfc6/src/chapters.rs) | The reader folds existing summaries and does not start a provider. | Keep the reader callable offline. A future producer may submit one scrubbed job for a finished turn. |
| [Mission lifecycle](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/docs/missions.md) and [program engine](https://github.com/vaportown/vapor/blob/95c5588dc48d8db1c47018914e1b52029649c55a/docs/programs.md) | The former can start a user Mission session in Rex. The latter replays a pure step. | Reuse their identities, journal, limits, and recovery. A program proposal gives no authority to start an unattended provider. |

The web app, browser, forum, content, and diagram repositories were also checked for direct provider invocation in product source. Examples containing command text are documentation. This inventory describes these pinned implementations. A new launcher needs its own entry.

## Decision

Start with one headless job (`run_isolated`) that produces a short turn summary, chapter boundary decision, and revised chapter summary together whenever derived text is enabled (`trail.derived = on`), without requiring manual `vapor routing summary-grants` setup or opening a Rex terminal pane. The source is a finished parent turn with a stable exchange reference and revision. A correction uses a new revision and replays the affected suffix. Scrub at the host before any call. The person can restrict which vendor may receive the source (`helper.vendor-setting`). The job contains an opaque input reference in the queue. Private text is read only inside the worker for its authorized purpose. The approval judge and operational probes keep their existing behavior.

The rotation visits qualified light-tier model families (`Sonnet`, `Terra`, `Hydrogen`, decision 0908) equally when the eligible set is stable. Adding a second login for one provider does not double its share. The host filters by the purpose's tool-free isolation requirement, vendor policy, exclusive-slot switching state (`ExclusiveSlotState::Switching` harnesses are skipped), source availability, capacity, and remaining Fuel. It picks within the chosen family by the existing harness policy. The durable transaction checks the policy version and the current cursor, reserves capacity and worst-case cost, and records one key per source revision and purpose. Concurrent or repeated deliveries read the existing decision. Retries keep the identity of their original input and count as attempts. A timeout with uncertain spend retains the reservation until reconciliation. A provider that cannot enforce the required cap or tool restrictions is ineligible. A stopped or unavailable host leaves input pending. A daily limit and a per-source concurrency limit bound background work.

Derived system runs execute headlessly in an isolated scratch directory and never open or manage Rex panes (`mission.system.rex` is retired). The default session list, alerts, and user-work comparisons exclude system runs, while local diagnostics can inspect their derived receipts, overhead, and failures. No timer is installed by replaying an example.

Persist only purpose, policy version, an opaque source/revision reference, model family, attempt outcome, and measured usage with price basis or an explicit unknown reason in the comparison record. Private summaries have their own per-purpose storage settings. Completion does not certify quality. Keep later judgments as separate, versioned measurements. Retain the eligible set and probabilities for a genuinely randomized experiment. A rotating sequence is useful for coverage, but it provides no randomization and makes no causal quality claim. Learning and quality reports need independent evaluation and an explicit local retention policy. Sharing derived records off-device needs separate permission.

## Alternatives

- Require a Rex pane and manual `summary-grants` configuration before digests run. Clutters terminal Multiplexer state, fails on headless Linux/Windows hosts without Rex, and leaves digests silently inert out of the box.
- Keep all helper calls invisible. That loses ownership and recovery information needed for durable work.
- Send the current approval judge through general small-model rotation. Its safety and outcome requirements differ from a title or summary.
- Retain provider transcripts for system work. Keeping the input at its existing source and an opaque reference to it avoids another copy of private text.

## Consequences

Decision 0910 still describes the treatment of untracked helper calls. `helper.not-a-session+3` keeps system runs out of default session lists while recording an inspectable derived receipt without Rex panes (`mission.system.rex` retired). The qualified tool-free rule (`helper.no-tools+2`), vendor restrictions (`helper.vendor-setting`), overhead accounting, and headroom limits apply across `Sonnet`, `Terra`, and `Hydrogen`.
