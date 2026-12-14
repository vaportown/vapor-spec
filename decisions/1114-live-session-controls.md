# 1114. Work with a session where you see it

## Status

proposed

## Context

A person sees a session reading files and wants to change the current turn or queue instructions for the next one. A badge can show a question without offering a way to answer it. Starting another session loses the conversation.

## Decision

Use the selected host and conversation for the whole action. Show [live activity](../behaviour/turns-and-summaries.md#live-activity) from public signals, without private reasoning, tool arguments, or a model call. A stale connection cannot supply live activity.

- A reply continues the session. Queue waits for a safe prompt through the [ordered inbox](0408-manual-switch-in-the-rotation-machine.md) and its [text checks](1613-typed-prompts-refuse-what-is-not-text.md). Steering changes the current turn. The host [checks support](1906-host-capabilities-as-fresh-facts.md) at the time of use. A side conversation, an interrupt, and typing into a busy terminal do not count.
- Answer a declared question through its open request. Group [questions extracted from a completed turn](0906-answers-go-as-prompts.md) into a follow-up. A headline or an extracted question never grants permission to act.
- For an approval, show the full action, allow time to read it, and let the person allow it once or decline. This extends [decision 1505](1505-one-decision-record.md) to a [verified local person](0402-who-asked-from-ingress.md). Session, plugin, and client program credentials cannot act as that person. Keep the same request checks for a paired person. Reread the pending request and refuse a changed screen, intervening input, or an answer already given elsewhere. A standing policy switch cannot answer this request.
- Recheck the target, turn or request, and current permission at delivery, including after a reconnect. An unavailable client or host leaves an explanation and a way to continue safely. Keep drafts [on the device](1109-inline-answers-grouped.md). A paired action requires its own permission. Read its details directly from the authorized host. Keep them out of [session sync](../behaviour/sync.md), push notifications, and [relayed summaries](../behaviour/vapor-trail-ui.md).

## Alternatives

Opening the terminal lets someone at that computer act. It leaves someone on a phone without an answer path. Treating queued text as immediate steering can send a correction after the work it should change.

## Consequences

Run the same journey separately in the desktop window, in the menu bar or tray without opening the window, and on a paired phone. Use the product controls against a disposable host with a scripted client. Check the effect at the client and what the person sees.

1. Start an ordinary session outside the app. Change its public activity twice. Watch it update, reply, and observe one new turn in that conversation with no new launch.
2. During work, queue two prompts and check order across turn boundaries. Steer a supported turn and see the change before it ends. Repeat without support and over a permission prompt. Neither refusal sends text or turns it into a queued prompt.
3. Answer a choice and a free-text question. Allow one action and decline another. Check the exact request, the unchanged policy, and withdrawal on the other devices.
4. Lose the reply after acceptance and check for a single effect. Try a changed request, a replacement conversation, and revocation with a send pending. No stale action reaches the client or restores private text.
5. Try a host that lacks the operation. Leave the draft intact and explain what the person can do next. On a read-only pairing, verify that viewing a session cannot send a reply or approve an action.

Link each test to its own journey and keep the three results separate in the [platform inventory](../platforms.json). A launch, a question displayed without an answer, or a simulator run alone cannot establish that a phone delivered a reply.
