# 1900. Requirements and host facts as data

## Status

proposed

## Context

The owner wants missions to say what they need, such as a signed-in browser profile or a platform, and to move between the person's computers.

## Decision

A definition may declare requirements as data, each a pattern over one kind of host fact with a kind (hard or preferred), an explanation, and a remedy; Vapor adds the requirements that follow from the definition's own parts and shows them as derived. Patterns are those triggers use; there is no expression language. Each requirement records its author. Facts are what a host says about itself: probes only read, never reach a network, and run nothing outside a known list; a failed probe makes facts unknown, never absent. A host publishes non-sensitive facts to the person's devices only as sealed rows it alone writes, and never publishes paths, contents, cookies, credentials, tokens, arguments, network names, addresses, or location. Facts help choose and explain; the host that would claim a mission evaluates hard requirements against its own fresh facts immediately before claiming. A browser sign-in fact tells cookies present apart from an identity the person attested, and only the person attests identity. Remedies are of fixed kinds, show their target and author, open only an https address on a site the requirement names, and never run a command.

## Alternatives

- An expression language for requirements: breaks the standing rule and is harder for models to write correctly.
- Publishing every fact: paths would leave the machine, and only the candidate's fresh check is trusted anyway.
- Identity attested by an agent: an agent could claim a sign-in the person never made.

## Consequences

- Counts such as "two ready accounts" wait for derived facts.
