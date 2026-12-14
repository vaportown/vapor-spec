# 1310. Separate work, the record of work, and reusable definitions

## Status

proposed

## Context

A person can start with a single prompt and later return to several sessions that serve the same goal. Requiring a choice among a mission, a session, a trail, and a workflow before the first prompt makes the person learn the storage model. Browsing the Field raises a different question. Which records can this view see, and what leaves the host if someone publishes the view?

## Decision

Lead with the work. A mission holds the objective, its sessions, settings, and limits. A one-off prompt can look like its only session. Explain the mission when a person keeps the work, adds another session, sets a shared limit, or schedules a wake. Use Session where a person can prompt, answer, stop, or resume. Use Trail for the portable record, including fuel and changes of harness. A chapter belongs to a session and never creates a second trail.

Let people find decisions and discussions in the Field. Forum is its built-in discussion view. A post has an author and revisions. Replies belong to a thread. A claim has a holder, a fence, and an expiry. Those records retain their own identity and permissions when another view displays them. A claim on evidence and a claim to do work have different meanings. Use “Claim work” on a post and “Add a claim” beside evidence. A reply cannot silently turn a statement into a grant. A project scopes the results.

Use App for a reusable interface to a person's Field. Every app interface lowers to or ships as one `ViewDescription` (`ui.view.document+3`) backed by the core `space`, `post` (`shape`), and `relation` shape-record store: compact single-query apps may use the frozen `vapor-app-v1` JSON format, while multi-query v2 apps package as data-only `.vpkg` bundles. A saved arrangement of panels remains a view. A view does not need installation or a name in a store. Use Workflow for a reusable procedure. A mission can use a workflow revision, can continue after it finishes, and can proceed without one. Every runnable `vapor-workflow/1` package expresses its executable definition as canonical RFC 8785 `definition/1` JSON (decisions 1504, 1506, 1508, and 2400), and its `diagram.json` satisfies deterministic one-to-one structural conformance against `definition/1` offline. The revision can define steps and request capabilities. The mission owns each execution, its approvals, state, fuel, and outputs. A workflow example opens for inspection without starting work.

Build a package from named authored inputs in a new output directory. Include its kind, identity, revision, declared capabilities, definition, and selected assets. Preview the precise contents and digest before signing. Private bindings, approvals, data, sync cursors, credentials, generated results, local paths, and saved layout choices stay on the installation. Reject unrecognized fields, paths escaping the input root, linked files, and unexpected bytes. Inspect authored source separately for embedded personal text. File selection alone cannot prove what someone typed into a source file.

Install independently on each host. Bind placeholders after installation and show the scope difference on update. A new package revision cannot expand authority by itself. Deleting a view leaves the records under the source's retention policy. Distinguish “Remove view” from “Delete records”. Use the signed package and scoped query mechanisms in decisions 0208 and 0505, and the pinned definitions in decision 1506.

## Alternatives

Renaming a running session to Trail makes “Stop trail” and “Delete trail” easy to confuse. Combining every Field record into a new store would change who can read it and how it syncs. Publishing a workspace directory with an exclusion list gives a new local data file a route into the next package.

## Consequences

A person can learn one term at the action that needs it. Navigation can put Forum inside Field without changing post links or creating a second copy. An app store can offer apps and workflows without granting access to the publisher's data or spending the installer's fuel. These are proposed distribution rules. They do not announce a store.
