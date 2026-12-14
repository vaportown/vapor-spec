# 1505. Every question is one Decision

## Status

proposed

## Context

An approval request, a usage limit, an ambiguous route, an agent's question, and an uncertain outcome each had a separate mechanism. One mechanism lets each be answered, delegated, and explained the same way.

## Decision

A Decision is one record with between one and eight named choices, an asker, a subject, a deadline, and a safe default that does no harm the person did not already accept; a question Decision may also accept a byte-bounded free-text (`Text`) or multi-choice (`Multi`) answer payload validated whole at ingress against control characters (decisions 1510 and 1613). It is offered to the mission's rules, then its program, then its manager model, then the person, skipping stages its kind does not allow. A stage that passes, fails, times out, or names a choice it may not choose hands it on, and an answer takes effect only while the Decision is open and at that stage. Handoffs, self-changes under ask, changes outside the self-change limits, grants, and approvals on the fixed floor are the person's alone. Approvals keep every property of the judge: the floor goes to the person, no stage but the person chooses anything other than allowing once or leaving it to the person, Vapor never refuses on the person's behalf, a failure goes to the person, the review mode only records the judge's verdict, and a mission rule answers only one simple command matched by its parsed words. At the person stage of an approval, the person may answer either in the session's terminal or with `"allow once"` or `"decline"` from a verified `Person`-authenticated paired Vapor surface (decision 0402) only when that surface renders the full parsed command and arguments (never blind-approving redacted push notifications) and binds the submission to `(decision_id, request_digest)` verified on reread (`approval-request.reread`, unchanged screen and zero local keystrokes); standing approval-policy edits remain host-local. Ending a mission withdraws its open Decisions; decision 1610 adds the one exception for a Decision about an uncertain outcome opened after the end. A manager's answer is one of the Decision's named choices, bounded by the mission's limits on parallel sessions, effort, ultra mode size, fuel, and waiting (`manager.decision.limited`); when a manager pins ultra mode on or off for a session, routing keeps that choice (`manager.decision.ultra-pin`); and any text from outside Vapor or from a working session reaches the manager labelled as data apart from its instructions (`manager.input.labelled`).

## Alternatives

- Approval rules matched by a text prefix: a chained command would pass.
- Blindly approving from redacted push cards or unverified surfaces: the person could approve a mutated or unseen command, or permanently widen standing policy from a remote card.

## Consequences

- Needs-you records, Forum questions, and approval requests become views of Decisions as each is built.
- Decision 0303 is superseded by this record.
