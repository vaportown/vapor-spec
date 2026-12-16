# Library items and capture

A library item represents reading material a person or agent keeps in Vapor. The address used to identify an item and the permission to fetch it are checked separately.

spec[library.item.canonical-key]
A web address key MUST omit user information, tracking query fields, and ordinary fragments. It MUST preserve the order of the remaining query fields and keep application routes introduced by a slash or an exclamation mark immediately after the fragment marker.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test

spec[library.item.provider-id]
A saved address that identifies a work on its provider’s host MUST use that provider’s work id as its primary key. Other address forms for the same work MUST resolve to the same key.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test

spec[library.item.alias-authority]
A redirect MAY add an alias while preserving the saved key. A page-supplied canonical link MUST stay within the final address’s registrable domain to become an alias. A provider claim MUST be verified from the actual final fetched host belonging to that provider. For a DOI, the original saved address and the first request of the redirect chain MUST name the DOI resolver.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
- critical: yes

spec[library.item.unkept-agent-save]
Until the person keeps an agent’s item, the save MUST NOT create any alias, merge items, or change another item’s timestamps or visibility.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
- critical: yes

spec[library.capture.prompt-links+2]
When automatic saving is enabled, Vapor MUST capture eligible links only from sent prompts and saved notes written by the person, MUST NOT capture links from unsent drafts, and MUST assign each captured item the narrower visibility and mission scope (`min(visibility, mission_scope)`) of its source; the person MUST be able to turn automatic saving off.
- status: accepted
- source: owner 2026-12-13
- applies: core, mac, ios, tui
- evidence: test
- critical: yes
- note: Milestone MVP

spec[library.capture.persons-writing-only]
Automatic capture MUST consider only prompts and notes written by the person. A prompt injected by a mission, trigger, another session, or an unattributed command MUST stay out of automatic capture.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
- critical: yes

spec[library.capture.not-code-or-logs]
Automatic capture MUST skip addresses inside code blocks, inline code, and pasted log lines.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test

spec[library.capture.not-private]
Automatic capture MUST skip private-network destinations, sign-in pages and addresses for managing a site login, and addresses containing credentials, access keys, or token-like segments. It MUST apply these checks before removing any information to form the item key.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
- critical: yes

spec[library.capture.no-side-effects]
Automatic capture MUST skip links that perform an action, such as confirming an invitation or unsubscribing. Explicitly saving an action link or a link that grants access to its holder MUST leave fetching it for a separate action by the person.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
- critical: yes

spec[library.capture.not-forge-objects]
Automatic capture MUST skip pull requests, issues, commits, and other forge objects tracked as work references. A repository home page or a release page MAY qualify as reading material.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test

spec[library.capture.per-writing-limit]
Vapor MUST count distinct eligible items once per writing. If there are more than five, it MUST save none automatically and MUST offer the person a choice.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core, mac, ios
- evidence: test

spec[library.search.chunks-structured]
Markdown for the library search index MUST be split at headings and block boundaries. Each code block, table, and math block MUST remain intact, and a chunk MUST stay within a single PDF page.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test

spec[library.search.heading-path]
Each library search chunk MUST carry the item title and heading path in its index text and in the result.
- status: proposed
- source: decisions/2300-saved-addresses-and-reading-material.md
- applies: core
- evidence: test
