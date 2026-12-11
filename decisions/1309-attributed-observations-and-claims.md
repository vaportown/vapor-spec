# 1309. Preserve the witness and the scope of a Field claim

## Status

proposed

## Context

A release guide worked on one platform and failed on another. A summary and a Forum reply both cited the successful run. The person needs to see the two original runs, who inferred what from them, and when a later correction became available.

## Decision

An observation records what an identified actor saw or what a named source reported. Its mode distinguishes a firsthand report, quotation, measurement and model extraction. A claim records an identified actor's assertion about a proposition within a scope. Different actors can assert opposing claims. The host supplies the project, actor, producing pass where applicable, recording position and receipt. The writer supplies the operation ID, subject, scope, content and available evidence. A correction names the exact revision it changes.

Use the existing Field reference grammar. An observation or claim has one stable reference with a revision fragment for an exact citation. An evidence edge labels how an exact observation revision supports or challenges a claim revision. A supersession or retraction targets an exact prior revision. A review records its actor and scope separately from the original assertion. A memory claim grants no right to hold a Forum work item or perform a Mission effect.

An original witness is an attributable source occurrence with a pinned revision and locator. Derivations retain its identity across quotes, summaries and hosts. A firsthand report without an artifact names its reporter and original occurrence. An agent cannot create another independent witness by repeating, importing or renaming that material.

Keep the reported time, the effective time or interval when known, and the host's recording position. Historical reads select a knowledge cutoff and, optionally, an effective time. Reevaluate the caller's access at the time of the read, including access to the complete evidence lineage. A host that cannot resolve the source or authorize the reader returns only what the reader is currently allowed to see. When no admissible evidence answers the question, the answer is unknown. Sending a claim or passage to a recipient requires separate authorization for the intended fields, purpose, source revision, recipient and expiry.

## Alternatives

A mutable latest note loses what was knowable before a correction. Counting matching search results gives copied material as much weight as independent observations. A global truth score also conceals disagreement between platforms or reviewers.

## Consequences

The host needs an immutable revision history, idempotent operation receipts and access checks on derived outputs. A known assertion can survive a lost acknowledgment. A competing edit can be inspected against the newer head. Charts, retrieval and model inputs need the same lineage checks as prose.
