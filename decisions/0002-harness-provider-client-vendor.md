# 0002. Harness, provider, client, vendor, pool, and provider login

## Status

proposed

## Context

The owner named two of these concepts: a provider is a supported AI subscription product (Claude, Codex, or Antigravity), and a harness is one AI subscription profile on a machine. Two Codex logins on one machine are two Codex harnesses, and they are not interchangeable. The owner also expects harnesses built on other agent programs, such as a Codex subscription used through Hermes.

Today's code fuses three things into one value per provider: the agent program, the product that sells and meters usage, and the company whose models it serves. The evidence says they vary apart:

- Antigravity serves Claude models against a Google sign-in, so a model's maker is a property of a model, not of a harness.
- A Codex subscription used through Hermes is a second agent program on the sign-in of an existing Codex harness.
- OpenCode, OpenClaw, and Hermes each hold several sign-ins in one install.
- Usage limits are counted per sign-in at the provider. Two harnesses on one sign-in drain one set of meters, so rotation between them gains nothing.

Several records store harness ids: routing decisions, mission settings, placement rules, and Forum relations.

## Decision

Six nouns, related as follows:

| Noun | Meaning | Examples |
| --- | --- | --- |
| vendor | The company whose models a provider serves | Anthropic, OpenAI, Google |
| provider | The product that sells and meters usage | Claude, Codex, Antigravity |
| provider login | One sign-in at a provider. It owns the plan, the usage meters, and whether usage is included in the plan | One ChatGPT sign-in |
| client | The agent program a harness runs | Claude Code, the Codex CLI, the Antigravity CLI; later OpenCode, Hermes, and others |
| harness | A client, the provider login it is signed in to, and either an isolated configuration folder or a managed or exclusive host slot | `claude:work`, `codex:home`, `agy:default` |
| pool | All harnesses set up on one machine | |

- Every harness names one provider and one provider login. Several harnesses can share a provider login; they then share its meters.
- Each harness lists its offers: one model it can run, with that model's vendor, efforts, and billing. Routing chooses among offers.
- A usage limit marks the provider login limited, and every harness on that login leaves the candidates at once.
- Vapor starts each client unmodified and never reads, copies, or relays a provider credential.
- Exclusive-slot harnesses (where `config_dir` is `None` and one host slot serves one active sign-in at a time) guard switches with an atomic `ExclusiveSlotState::Switching` transition bounded by a 30-second lease watchdog, verifying `active_leases == {this_session}` before stopping the original child and recovering on any post-stop switch failure or daemon restart by continuing or pausing the session rather than leaving the slot wedged.
- Harness ids keep today's strings. When an id changes, the former id stays an alias of the harness for as long as the harness exists.
- "Provider account" is not used. "Provider login" names the sign-in, and the harness term's retired name stays out of spec text.

## Alternatives

- **Keep provider and client as one value, and add each new agent program as a new provider.** It cannot express a Codex sign-in used through Hermes, and it counts one sign-in's usage twice.
- **Count usage limits per harness.** Rotation could land on another harness of the same exhausted sign-in.
- **Read the clients' credential stores to switch sign-ins inside one harness.** One vendor's terms forbid it, and token rotation makes copied tokens sign each other out.
- **Make harness ids opaque and immutable.** Every stored id today is a readable string. Migrating every store buys nothing an alias does not.

## Consequences

- A provider login record and its route are new, and the harness record gains its client, its provider login key, how the client picks its login, its abilities, and its aliases.
- Rotation excludes harnesses by provider login, not only by harness.
- Antigravity supports one sign-in per machine today, so it has one harness per machine. Codex can refuse a harness at a per-device limit, which is a state apart from a usage limit.
- Other clients arrive later through a harness definition and a second session driver. The records above already hold them.
