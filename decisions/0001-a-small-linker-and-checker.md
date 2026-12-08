# 0001. A small linker and checker instead of a spec framework

## Status

proposed

## Context

The owner asked for "a canonical single source of truth spec" that is encoded throughout the Vapor projects and used to grow and verify them, and suggested the suite might build its own small system. The suite needs six things at once:

- One glossary whose renames are recorded and then enforced in every repository.
- Behaviour statements with stable ids that survive edits to their wording.
- Links from each statement to the code that implements it and to four kinds of evidence the repositories already run: tests, journeys, formal models and proofs, and budgets.
- Coverage of several repositories in Rust, Swift, Python, and TypeScript.
- A drift check that gives the same answer every time it runs.
- A state for each statement that follows from that evidence.

The repositories already hold strong evidence (TLA+ models with a trace validator, Lean proofs, property tests, a simulator, and enforced budgets), and none of it says which statement of intent it supports.

## Decision

Build a small system of our own: a glossary, behaviour statements with stable versioned ids, decision records, markers in code, tests, models, and proofs that cite statement ids (`impl`, `verify`, `ref`), and one deterministic tool. The tool parses the spec, builds one index, counts retired names in each repository against a ledger that may only fall, resolves markers and evidence pointers, and derives each statement's state. It uses the Python standard library only, no network, no database, and no model. A failure names the file, the line, and the fix.

The spec repository holds only definitions. A product repository carries a pinned copy of one release and runs the check in its required CI job.

## Alternatives

- **A planning framework (GitHub Spec Kit, Amazon Kiro, OpenSpec, or BMAD).** Each steers one change from idea to code by generating requirement, design, and plan documents. None has a glossary with enforced renames or links from a statement to existing code and evidence through a deterministic check, and their checks that code matches the spec are run by a model. Spec Kit's own repository does not track its feature specs, OpenSpec identifies a requirement by its header text, BMAD makes the ticket the spec, and Kiro's spec mode lives inside one agent product that this suite does not wrap.
- **A project-scoped checker with a lexicon (PostHog Coherence).** It is the closest in spirit: a lexicon with rejected names, named invariants, and a deterministic check. Its scope is one project, its lexicon is not shared above the project, and it bundles no Swift support. A suite-wide glossary would be a plugin layer we would write and maintain ourselves.
- **An existing requirement linker (tracey).** Its marker syntax is close to ours, with `impl` and `verify` verbs and `+N` versions. It has no glossary, no derived state from evidence, reaches other repositories only by relative path, and a second major version is in preparation. We keep a compatible marker syntax and do not depend on the tool.
- **Spec prose in agent instruction files.** A controlled study found that context files do not generally raise success rates on coding work and do raise inference cost. Instruction files carry a pointer to the spec pin and the compact glossary, not the spec.

## Consequences

- The suite maintains one small tool and its format. Every rule the tool enforces is written in `FORMAT.md`, and anything the format does not allow is an error.
- The check proves linkage and vocabulary, not truth. Whether a test proves its statement is a matter for review and for the evidence kinds named on each statement.
- Coverage gaps are reported and never fail a build, so the gate stays narrow enough that nobody routes around it.
- A later framework can read the same files: statements are Markdown, markers are comments, and the index is JSON.
