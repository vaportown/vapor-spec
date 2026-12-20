# 0916. Local Ollama can be the last automatic summary backup

## Status

accepted

## Context

A busy Sonnet login can leave finished turns without summaries. On 2026-12-20 the owner chose to keep Codex and Antigravity as optional backups and allow one final local option.

## Decision

When Claude Sonnet cannot start an automatic summary, Vapor can try the backups the person has allowed on that host. It checks Codex first, then Antigravity, then local Ollama. It skips unselected helpers. Once a request may have gone out, the host cannot try another helper for that turn. A busy login does not grant permission to share text with another provider.

The local choice is the only exception to the harness requirement for final responses. It covers the same single call for a finished turn, including its chapter, outcome and questions. It does not authorize a local model for an independent title request, a judge, a Mission pass or a chat.

The option uses the OpenCode checks for installed Ollama weights. The host calls Ollama directly over loopback. It verifies the installation, identity, parameter count and available context before inference. A model with an unknown size, more than eight billion parameters, remote execution or insufficient context cannot receive the turn. No download, agent session, tools or OpenRouter payment is part of this choice.

## Alternatives

Waiting for a free subscription alone leaves some hosts idle even when an eligible local model is available. Starting an OpenCode session would bring project configuration, tools and possible charges into a background summary.

## Consequences

The current host offers backups only with all three conversation sources, automatic Sonnet selection and low effort. The host accepts the name `opencode` for compatibility. Settings can label this destination and explain how it works without listing installed models or offering downloads. This clarifies the scope of [decision 0912](0912-local-models-internal.md). Choosing a backup does not add a new source of conversations or change a pinned model.

The same authorization, redaction, single-attempt and fuel limits apply. A verified local call records zero fuel. If no selected helper qualifies, the original response remains available and the host can wait for capacity.

### Checks

- Keep a host with no backup permission on its original route. Check selected subsets in order, including local alone.
- Withdraw permission or replace the model between selection and dispatch. Check that the old selection cannot send the turn.
- Reject a cloud alias, an ambiguous name, an oversized model and a redirect. Never forward the text to an alternative after an uncertain send.
- Compare one completed result against the turn. Check the outcome, questions, chapter decision and the separate local receipt.
