# 1905. A forced move holds outside steps

## Status

proposed

## Context

The person can force a mission away from a host that cannot be reached, so that the mission runs elsewhere. The owner asked that missions move easily between computers and that the same mission never run twice by accident. A forced move cannot ask the old holder what it did. That holder may have started outside effects, read answers the relay served it, or produced results after the last carry, and it may come back later with reports. Before a mission's requirements can refuse a host, each host also has to say what it can do with each harness, not only whether one is installed.

## Decision

- Each host describes each installed harness by a closed list of capabilities. A value is `yes`, `no`, or `unknown`, from the product's table of qualified versions and a help-text probe, with the more limiting value winning. The permission modes a harness can start in are one capability, and a mode counts only where Vapor's adapter passes nothing but that harness's allowed arguments.
- A claim version, a move request, and a force count only if their signer still holds the needed capability when the act is used. Holders follow one another only by a release or a force, and the relay accepts rows only from the current holder.
- After a force, the relay serves the displaced holder nothing of the mission except the notice, and accepts from it one late batch whose item set is fixed when it is built.
- The new holder treats every outside effect an earlier holder may have started as uncertain, keys every carried planned effect to its own claim, asks the person before stepping an entry the relay served to an earlier holder, and applies a late batch only whole.
- A step on a result that came outside any batch waits, if it would act outside the mission or reach a child, until every displaced holder has parked cleanly or sent its batch, or until the person is asked after an hour. Steps that change only the mission's own state go on.

## Alternatives

- Letting the new holder act at once and reconcile later: an outside effect could happen twice, which is the failure the owner asked to prevent.
- Waiting for the old holder without limit: a lost laptop would stop the mission for good.

## Consequences

- A forced move can leave work waiting on the person for up to an hour, and the person sees why.
- The model checker covers the late batch, re-keying, and the hold on outside steps.
