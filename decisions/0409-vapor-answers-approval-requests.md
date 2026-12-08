# 0409. Vapor answers approval requests through a judge

## Status

proposed

## Context

Claude Code, Codex, and Antigravity each stop and ask before they run a command, edit a file, or call a network service. Each client has its own auto mode, and the three disagree on what still needs a person: Antigravity asks most often. A person who has left the computer comes back to a session that sat idle on one question for an hour. The owner wants these sessions to keep running, wants Vapor's answers kept in the trail, and wants the timeline to show when Vapor acted on its own.

Vapor already reads each client's screen and already answers the folder question a client asks at launch. Answering an approval request differs in one way that matters: the person gave the client no answer, so Vapor has to decide on the person's behalf.

## Decision

When a client shows an approval request, Vapor reads the request from the screen and asks a judge. The judge is a model on a harness from the pool, chosen from any provider at a mid-tier model, so no one provider's usage carries every decision. The judge runs without tools and receives the request, the reason the client gave, the session's folder, and the end of the screen as data. It approves a request that is a plausible step toward the session's work, including network calls, deploys, and publishing. It leaves to the person a request that is off the work, destructive, or one it is unsure of.

A fixed floor sits under the judge. A request to delete outside the session's folder, force-push a default branch, read or send credentials, or pay or buy goes to the person whatever the judge says.

Vapor only ever approves. It never declines a request and never picks a choice that approves later requests too, such as "always allow". Before it presses a key it reads the request again, and it answers only when the request is unchanged and the person has typed nothing in the session since the request was drawn. A request the judge cannot answer in time, or that no harness is free to judge, goes to the person.

While the judge reviews, the session stays working. A request that goes to the person opens a needs-you notification, which reminds the person until it is resolved and is withdrawn from every surface when the request is answered or leaves the screen.

The trail records each approval request and its outcome: who answered it, the judge's provider and model, and the judge's reason. The timeline marks each action Vapor took on its own, approvals and switches alike, with the Vapor mark.

## Alternatives

- Turn on each client's own skip-all mode. It removes every question, applies no judgment, and differs per client.
- Let the judge decline requests. A wrong decline stops work as surely as a question, and the client's decline paths differ; a person can still decline from the notification.
- Answer with the client's "always allow" choice to save later judgments. It widens the client's stored permissions beyond one request.
- Run the judge on one fixed provider. It spends that provider's usage on every decision and fails when that provider is at its limit.

## Consequences

- Sessions keep running through most approval requests, and each answer costs one short judge turn on some harness.
- The floor list is code, not judgment, so a prompt written into the screen cannot talk the judge past it.
- The trail gains Vapor-written trail events for approval requests, and the timeline draws them beside switches.
- Notifications for approval requests depend on the notification record of decision 0206.
