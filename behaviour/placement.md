# Mission placement

A kept mission can say what it needs from a host, as data, and the person can move it between their computers. Vapor makes sure that at most one of the person's computers runs a mission's unattended work at a time, under stated assumptions: the relay at vapor.town keeps an ordered chain of claims for each mission, and the host that holds the claim may act unattended only while its lease, counted on its own clocks, has not run out. These are assumptions, not proofs. If vapor.town misbehaved, a mission could run on two computers at once; it still cannot move a mission the person did not move.

## Requirements and facts

A requirement is a pattern over one kind of host fact. Facts are what a host says about itself: they help choose and explain, and the host that would claim the mission checks its own fresh facts last.

spec[placement.requires.data]
A mission's definition MAY declare requirements as data, each naming a kind of host fact and a pattern over it, with a kind (hard or preferred), an explanation, and a remedy.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.requires.patterns-only]
Requirements MUST use only the pattern forms that triggers use; Vapor MUST NOT evaluate an expression language in requirements.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.requires.one-instance]
A requirement MUST be judged against one instance of its fact kind at a time, and MUST be reported unknown, never met, when the deciding facts are stale; a version that cannot be compared MUST NOT match a version bound.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.requires.derived]
Vapor MUST add the requirements that follow from a definition's own parts and MUST show them as derived.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.requires.author-recorded]
Every requirement MUST record whether the person, a named session, or Vapor itself wrote it, and Vapor MUST show that author wherever the requirement or its remedy is shown.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.requires.agent-never-moves]
A requirement written by a mission's own agent MUST NOT cause the mission to move; at most it MAY cause Vapor to ask the person.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test, model

spec[placement.remedy.fixed-kinds]
A remedy MUST be one of a fixed set of kinds, and the person MUST see its target and its author before acting on it.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.remedy.signin-site]
A sign-in remedy MUST name a browser profile and a site that its requirement names, and MUST open only an https address on that site, shown to the person before it opens.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core, browser
- evidence: test

spec[placement.remedy.never-run]
Vapor MUST NOT run a command a remedy names, and MUST NOT show a command written by a mission's agent as a remedy.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.kinds]
Every fact kind, its fields, how it is probed, how long it stays fresh, and what of it leaves the host MUST be listed by `vapor describe fact`.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.probes-read-only]
Fact probes MUST NOT write, MUST NOT reach a network, and MUST NOT run a program outside the version catalogue or the person's own list.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.probe-failure-unknown]
A probe that fails or times out MUST make its facts unknown, never absent.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.published-sealed]
A host MUST publish its facts to the person's other devices only as sealed rows that it alone writes.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.never-published]
A host MUST NOT publish paths, file contents, cookies or website data, credentials, tokens, process arguments, network names, addresses, or location as facts.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.self-attested]
Facts MUST be treated as what a host says about itself: they MAY choose a candidate host and explain, and MUST NOT decide by themselves that a host meets a mission's requirements.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.verdict.local-final]
A host MUST evaluate a mission's hard placement requirements against fresh local facts immediately before it claims the mission, and MUST NOT claim when any fails.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test, model

spec[placement.signin.levels]
A browser sign-in fact MUST distinguish cookies present from an identity the person attested, and MUST say that cookies are not proof of being signed in.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core, browser
- evidence: test

spec[placement.signin.no-move]
Vapor MUST NOT move browser profiles, cookies, logins, or credentials between machines; a sign-in a mission needs on another host MUST be obtained by a sign-in handoff on that host.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core, browser
- evidence: test

spec[placement.signin.identity-person-only]
Only the person MAY attest which identity is signed in; Vapor MUST NOT read an identity from page content and MUST NOT accept one from an agent.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core, browser
- evidence: test

spec[placement.unmet-decision]
When the mission's host cannot run it, Vapor MUST ask the person with one Decision that names each unmet requirement, the act that would meet it, and the hosts that can run it.
- status: proposed
- source: decisions/1900-requirements-and-facts-as-data.md
- applies: core
- evidence: test

spec[placement.facts.harness-capabilities]
A host MUST describe each installed harness by a list of capabilities, so that a mission's requirement on a capability refuses a host before any session starts there.
- status: accepted
- source: owner 2026-12-09
- applies: core
- evidence: test

spec[placement.facts.capability-derived]
The list of harness capabilities MUST be closed, and each capability MUST be `yes`, `no`, or `unknown`, derived from the product's table of qualified versions and a read-only help-text probe, with the more limiting value winning, and `unknown` MUST never be taken as `yes` or `no`.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test

spec[placement.facts.mode-order]
A host MUST list the permission modes it can start each harness in, ordered ask, reviewed, full auto, and a harness flag that removes every check MUST NOT count as full auto.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test

spec[placement.facts.argument-allow-list]
A permission mode MUST count as offered only where Vapor's adapter passes nothing but arguments on that harness's closed allow-list, and a launch that is not the person's own MUST refuse any other argument and any flag the adapter does not know.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test
- critical: yes

spec[placement.requires.capability-named]
A mission's requirement on a capability MUST refuse a host, or a child session's start before it is planned, with the missing capability named in plain words.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core, mac, ios, tui
- evidence: test, journey

## Who moves a mission

In this version only the person moves a mission between hosts.

spec[placement.only-person-moves]
In this version a mission MUST move between hosts only by the person's own act: a move now, a request to move when the claim holder is next online, or a forced move made at that moment.
- status: proposed
- source: decisions/1901-only-the-person-moves-a-mission.md
- applies: core
- evidence: test, model

spec[placement.self.narrowing-applies]
A mission's own agent MAY add or narrow requirements under its evolve setting.
- status: proposed
- source: decisions/1901-only-the-person-moves-a-mission.md
- applies: core
- evidence: test

spec[placement.self.loosening-asks]
Removing or widening a requirement, changing its author, or changing a home setting by a mission's own agent MUST be a Decision for the person.
- status: proposed
- source: decisions/1901-only-the-person-moves-a-mission.md
- applies: core
- evidence: test

spec[placement.self.home-asks]
Every home setting MUST be changeable only by the person.
- status: proposed
- source: decisions/1901-only-the-person-moves-a-mission.md
- applies: core
- evidence: test

spec[placement.self.no-self-move]
A change a mission makes to itself, including a later change of a fact that a requirement it added reads, MUST NOT by itself move the mission to another host.
- status: proposed
- source: decisions/1901-only-the-person-moves-a-mission.md
- applies: core
- evidence: test, model

## One running host

The claim number is the fencing number in every effect key. A host checks its claim and lease inside the transaction that commits, and again at the moment a later act reaches outside Vapor.

spec[claim.chain]
Each kept mission MUST have one claim chain of signed versions, each naming its parent, appended by the relay only at the head.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.fencing-number]
A claim version's number MUST be exactly one more than its parent's, and the claim holder's fencing number MUST be the number of the version that made it claim holder.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.create-by-origin]
The first version of a mission's claim chain MUST be signed by the device of the host that created the mission, or, in a new device group, by the device the previous chain's head named.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.lease]
A host MUST NOT commit an unattended step of a mission, or start an unattended outside effect of it, unless it holds the mission's claim and its lease has not run out on BOTH its sleep-counting clock and its calendar clock, each measured from when it sent the request that last confirmed the claim, and the two elapsed times agree within two seconds plus drift; any other reading, and any change of the calendar clock, MUST void the lease until the host confirms online.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.park]
Before the computer sleeps, a host MUST void its leases durably and then tell the relay, and MUST NOT act unattended again before a new confirmation.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.lock-delay+2]
After a forced move, the new claim holder MUST wait out a lock delay on its own clock before starting unattended work, unless the person chose to start at once. That delay MUST cover the maximum remaining lease plus clock-skew bound across every unparked prior claim holder since the fenced carry.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.start-now-person]
Starting a forced move's work before the old claim holder's lease has run out MUST be the person's explicit choice, made after being told that the work may run twice and until when the other computer may still be working.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.intent-write-ahead]
While the relay can be reached, an unattended outside effect MUST NOT start until its intent is accepted by the relay at the claim holder's current claim number.
- status: retired
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model
- replaced-by: claim.lock-delay
- note: Retired so unattended outside effects do not block on synchronous WAN intent writes; single-holder fencing relies on durable relay claim versions, transitive lock delays (`claim.lock-delay`), and carry-bound forced-move recovery (decision 1905).

spec[claim.owned-rows-fenced]
The relay MUST refuse every synced row of a mission written at a claim that is not the current claim holder's, except a report of a result or of an act already done, which starts nothing.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.step-fenced]
A host MUST check its claim and lease inside the transaction that commits a step or starts an effect, never only before computing it.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.late-act-confirmed]
A session wrapper MUST NOT type a prompt a mission queued unless the mission's lease is valid when the daemon grants it, and MUST type it within 30 seconds of that grant or ask again.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.approvals-to-person]
While a mission's claim is not held with a valid lease on a host, approvals for that mission's sessions on that host MUST go to the person; when the claim is lost, open approvals MUST be denied.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.attended-not-blocked]
The person's own acts on a host MUST NOT be blocked by a claim that is not live, and MUST be reported to the person if the claim turns out to have moved.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.refusal-not-outage]
A host MUST treat an authenticated refusal from the relay as an answer that stops or ends its claim, and MUST treat only transport failures as the relay being unreachable.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.restore-gated+2]
A host MUST NOT confirm or act on a claim before checking that its store was not restored or copied, and MUST gate recovery after a restore strictly on durable relay claim-fence confirmation, the relay's newest accepted carry, and any required lock delay.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.suspend-safe]
A computer whose clock may stop while it is suspended, including by default any computer that detects it runs under a hypervisor, MUST NOT act unattended for a mission while it cannot reach vapor.town, unless it has passed the clock qualification across a real sleep and, when a hypervisor is detected, the person has declared it safe.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.suspicion-voids+2]
A host MUST void its lease and confirm online before its next unattended act upon a sleep-counting versus calendar-clock suspend jump, a sleep or hypervisor resume notice, lease-expiry overrun, or a peer-reported higher claim version. A network change or a late local scheduling wake alone MUST NOT void an unexpired lease.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.later-acts-fenced]
An act Vapor carries out after the step that caused it, such as a command rule's run or a notification's delivery, MUST check the mission's claim and lease again at the moment it acts.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.act-bound-enforced]
Every unattended act MUST re-check the mission's lease immediately before it reaches outside Vapor, and MUST NOT act on a check older than 30 seconds.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test

spec[claim.one-holder]
Under the stated assumptions, at most one of the person's computers MUST commit unattended steps or start unattended outside effects of a mission at any moment.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: model

spec[claim.no-clock-agreement]
The one-host guarantee MUST NOT depend on agreement between computers' clocks, only on bounds on their rates.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: model

spec[claim.duplicates-detectable]
After a forced move, every outside effect the old claim holder had started without a known result MUST be shown as uncertain on the new claim holder and MUST NOT be repeated without the person.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.removed-holds-nothing]
A device removed from the person's group MUST NOT get any mission row accepted except reports, and MUST stop a mission's unattended work no later than its lease's end.
- status: proposed
- source: decisions/1902-one-claim-chain-and-a-lease.md
- applies: core
- evidence: test, model

spec[claim.authority-at-use]
A claim version, a move request, and a force MUST be honoured only if their signer is, when the relay appends them or the holder uses them, an active member holding the capability the act needs, so that a capability revoked or a device removed or replaced after signing makes the act refused.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model
- critical: yes

spec[claim.holder-by-rule]
Every holder of a mission's claim after the first MUST be the target or the releaser of a release, or the target of a force signed with the app's keys, and the relay MUST accept a mission's rows only from the current holder at the current claim number.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: model
- critical: yes

spec[claim.forced-away-served-nothing+2]
After a force, the relay MUST serve a displaced claim holder nothing of that mission on any route except the notice that it was forced away, and MUST accept from it only a signed dead-letter tenure receipt reporting what committed during its displaced tenure.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model
- critical: yes

## What the claim cannot fence

Vapor says plainly what moving a mission does not stop.

spec[claim.honest-limit]
The public text MUST say that an agent's turn already running can act outside Vapor until it ends, which can take hours; that processes it started, jobs it scheduled, work it started with a harness vendor, and the person's own sessions are not stopped by moving its mission; that a pause between Vapor's last check and an act can let an offline computer's act land after the mission moved; and that a machine frozen without notice, such as a paused virtual machine, can keep working for at most its remaining lease after it resumes, while computers that sleep normally cannot.
- status: proposed
- source: decisions/1904-what-the-claim-cannot-fence.md
- applies: core
- evidence: none

spec[claim.relay-trust]
The public text MUST say that the one-host guarantee assumes vapor.town follows its rules and the computers' clocks run at roughly honest rates; that if vapor.town misbehaved, a mission could run on two of the person's computers at once, a move the person cancelled could still go ahead until its request expires, and missions could be stopped from moving or from working once their time without vapor.town runs out; and that vapor.town cannot move a mission the person did not move, because every move is signed by the person's own device.
- status: proposed
- source: decisions/1904-what-the-claim-cannot-fence.md
- applies: core
- evidence: none

## Transfer

A transfer moves the mission's deciding state as one sealed document. It never moves files, credentials, logins, or transcripts.

spec[transfer.orderly.steps]
An orderly transfer MUST quiesce, seal, release, claim, and resume in that order, each step recorded and each before release cancellable without loss.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test, model

spec[transfer.carry.hash]
A transfer MUST move the mission's deciding state as one sealed document named by its hash, and the new claim holder MUST verify the hash before claiming.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test

spec[transfer.cancel-every-step]
The person MUST be able to cancel a transfer at every step before the new claim holder claims, and a cancel MUST leave the mission running where it was.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test

spec[transfer.import-once]
A new claim holder MUST import a transfer at most once, even across a crash.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test, model

spec[transfer.descendants-move]
A mission's child missions MUST be fenced by its claim and MUST move with it in the same transfer.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test, model

spec[transfer.return-clean]
When a mission returns to a computer that ran it before, nothing from that computer's earlier tenure MUST be answered, fired, or counted again.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test, model

spec[transfer.request-bound]
A request to move a mission later MUST be used at most once, only while the mission's claim is the one the person saw, only before it expires, and, while vapor.town follows its rules, never after the person cancelled it.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test, model

spec[transfer.no-files]
A transfer MUST NOT copy, sync, push, or pull files; the project's state MUST reach another host only by the person's own means.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test

spec[transfer.no-credentials]
A transfer MUST NOT move credentials, tokens, harness logins, or session transcripts.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test

spec[transfer.journal-stays]
Each host MUST keep the journal of its own tenure of a mission; a transfer MUST NOT copy the journal beyond the parts that decide future behaviour.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core
- evidence: test

spec[transfer.phone-never-runs]
A phone MAY show where missions run, answer placement Decisions, and start or force a move, and MUST NOT hold a claim or run a mission.
- status: proposed
- source: decisions/1903-transfer-by-a-sealed-carry.md
- applies: core, ios
- evidence: test

## After a forced move

When every prior holder since the fenced carry parked at that carry, the carried epoch resumes immediately. When a forced move displaces an unparked holder, the person's single forced-move confirmation gesture shows the carry's checkpoint age and binds resumption after the lock delay to the carry hash: carried in-flight outside effects are imported as unknown, overlapping timers wait in the mailbox during the lock delay, and the mission downgrades to paused only if a displaced holder uploads a signed dead-letter tenure receipt showing post-carry steps before resumption fires.

spec[transfer.forced-no-auto-duplicate+2]
When a forced move is confirmed with automatic resumption after the lock delay, the confirmation gesture MUST show the carry's checkpoint age and bind to the carry hash. The new claim holder MUST import carried in-flight outside effects as unknown so they never repeat automatically, and MUST hold timers overlapping the lock delay in the mailbox until the delay ends.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core, mac, ios, tui
- evidence: test, model
- critical: yes

spec[transfer.forced-served-entry]
After a forced move, the new holder MUST ask the person whether to apply or skip a carried answer or mailbox entry that the relay served to any earlier holder during its lease, when stepping it would start an outside effect or reach a child, unless that holder parked cleanly at the fenced carry's revision; otherwise it MUST apply the entry without asking.
- status: retired
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core, mac, ios, tui
- evidence: test, model
- critical: yes
- replaced-by: transfer.forced.dead-letter-pause
- note: Retired with relay serve-order receipts in favour of carry-hash-bound `resume_after_delay` and dead-letter tenure receipts (decision 1905).

spec[transfer.forced-every-claim+2]
A forced import MUST accept signed dead-letter tenure receipts for every displaced claim from the fenced carry through the forced claim, and MAY resolve an imported unknown effect from an authenticated outcome in those receipts.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model

spec[transfer.clean-park-own-tenure+2]
A park MUST speak only for the parked host's own tenure; when every prior claim holder since the fenced carry parked at that carry, the new claim holder MUST resume the carried mission immediately with no lock delay and keep carried planned effects planned.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model

spec[transfer.import-rekey]
Every carried planned effect MUST be keyed to the importing host's claim at import, so that no imported effect ever starts under an earlier holder's key.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model
- critical: yes

spec[transfer.late-batch]
A displaced holder MUST send its late result and intent reports for the mission as one batch whose item set is fixed when it is built, including a record of every step that consumed a result, and the new holder MUST NOT resolve a row from, or step on, any item of that batch until the whole batch has arrived and been applied at once; the consumption record MUST be what stops a dependent step from being planned twice.
- status: retired
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model
- critical: yes
- replaced-by: transfer.forced.dead-letter-pause
- note: Retired in favour of signed dead-letter tenure receipts and post-carry pause downgrade (decision 1905).

spec[transfer.late-batch.result-update]
After its batch is complete, a displaced holder MAY give each item it sent without a result that result once, under the same claim and from the same device, and the relay MUST refuse any second update for that item, any update for an item that carried a result, and any update from another device or claim.
- status: retired
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core
- evidence: test, model
- replaced-by: transfer.forced.dead-letter-pause
- note: Retired with `transfer.late-batch` (decision 1905).

spec[transfer.forced-outside-result]
After a forced move, a step on a result that did not come in a displaced holder's batch MUST wait, if it would start an outside effect or reach a child, until every holder displaced since the fenced carry has parked cleanly or delivered its complete batch, or until the person is asked, one hour after the force or at once when an outstanding holder's device is removed; a step that changes only the mission's own state MAY proceed.
- status: retired
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core, mac, ios, tui
- evidence: test, model
- critical: yes
- replaced-by: transfer.forced.dead-letter-pause
- note: Retired 1-hour split quarantine in favour of carry-hash-bound `resume_after_delay` and pause-on-divergence (decision 1905).

spec[transfer.forced.dead-letter-pause]
A forced move confirmed to resume after the lock delay MUST resume automatically when the lock delay expires if no displaced claim holder reports post-carry steps. If a displaced claim holder uploads a signed dead-letter tenure receipt reporting steps committed after the bound carry hash before resumption fires, Vapor MUST pause the mission for the person's inspection.
- status: proposed
- source: decisions/1905-a-forced-move-holds-outside-steps.md
- applies: core, mac, ios, tui
- evidence: test, model
- critical: yes

## Host capabilities

A capability offered by a host describes an operation it may be able to perform now. The host publishes a placement fact for it. A mission grant separately defines who can use that operation.

spec[placement.capability.scope]
A host capability MUST bind each offer to its issuing host, issuer, kind, opaque resource, operation, audience, revision and expiry.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core
- evidence: test

spec[placement.capability.extension]
An extension MUST contribute only kinds in its authorized namespace and MUST stay within the size, age and field bounds published for the kind.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core, plugins
- evidence: test

spec[placement.capability.discover]
A host MUST disclose only the capability fields permitted for the reader and MUST return the same public result for absent and undiscoverable resources.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core
- evidence: test

spec[placement.capability.revision]
A replica MUST retain the highest authenticated revision for each offer across restarts and MUST ignore older revisions after revocation.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core
- evidence: test, model

spec[placement.capability.use]
Before a capability is used, the owning host MUST recheck the current caller's grant and fresh evidence for that resource and operation.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core
- evidence: test

spec[placement.capability.history]
A historical capability observation saved to Field or a placement receipt retained by Trail MUST carry no authority to use that capability.
- status: proposed
- source: decisions/1906-host-capabilities-as-fresh-facts.md
- applies: core, trail
- evidence: test
