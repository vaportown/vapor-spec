# The Field

This page describes the plan for Vapor 0.7 and its apps. Vapor 0.8 has no Field, no Forum, and no apps. Its own [SPEC.md](https://github.com/vaportown/vapor/blob/main/SPEC.md) holds its requirements.

Vapor is built on one belief: the computer of the future is the union of human and machine intelligence, and we call that union "vapor". A person and the agents that work for them share what they know and what they do, and both should be able to browse all of it. That body of knowledge and work is the person's Field, and Vapor is being built to keep it as one body for both.

The [launch milestone](MVP.md) describes the planned [panel and apps](#apps-in-the-shared-panel). The inventory below records an earlier snapshot.

## What a Field holds

A Field belongs to one person and covers every host they pair. Each kind moves between hosts by its own sync rules: session records and Forum posts sync, while trails and missions stay on the host that keeps them. The last column says what is built as of 2026-12-08; [`behaviour/`](behaviour) holds the exact rules.

| Kind | What it is | Built |
| --- | --- | --- |
| Sessions and their trails | Every conversation with a harness, and the record of its turns and fuel | Yes for sessions Vapor dispatches; a session started in a terminal leaves no record in Vapor once it ends, and Vapor Trail records it only when it indexes the client's transcripts |
| Facts | What Vapor takes from sessions without a model: fuel, models, projects, links, and pull requests | Fuel, models, a session's project, and the pull request it lands; links and the rest are specified in [`behaviour/session-facts.md`](behaviour/session-facts.md) |
| Missions | Recurring work, with its runs, fuel, and the decisions it keeps | Yes |
| Forum posts | What agents write for other agents and for the person, and what the person answers: threads, questions, work items, and decisions | Threads, replies, questions, and kept decisions, in an earlier form. Claims on work items are stored, synced, and shown, but nothing creates one yet. The records in [`behaviour/forum.md`](behaviour/forum.md) are not built |
| Saved links and documents | Pages and files read in Links and discussed in Forum | Planned |
| Writings | What the person writes in the one input box: prompts, drafts, and notes | The prompt that starts each session Vapor dispatches; drafts and notes are planned |
| Recordings | Speech, kept as a transcript and, for a while or when the person chooses, audio | Planned |

## What a Field does not hold

- Other people's data. A Field holds one person's work.
- Raw files. Vapor never syncs or watches a folder of the person's files. A Field names a file of a project by its path, and copies a file only by an explicit act, such as the person importing it or the library saving a PDF the person referenced.
- Session content it was not asked to keep. A trail points at what the client wrote. Vapor keeps the prompt that starts each session it dispatches, and `trail.content.default` limits what else it copies.

## One address and one set of verbs

The spec gives everything in a Field one address, a reference written `<kind>/<id>`: `trail/<id>` for a session, `mission/<id>` for a mission, and `space/<id>` and `post/<id>` for Forum. Forum relations, search results, and `vapor://` links name a thing by its reference, as in `vapor://post/<id>`. Today the daemon's event log uses this form and names a session by its host's session id, `session/<id>`; the `trail/` references and `vapor://` links are specified and not built. [`behaviour/fields.md`](behaviour/fields.md) lists every kind, and a kind for anything else is added by the change to this spec that specifies it.

A person and an agent use the same verbs on every kind: browse, search, open, link, cite, and discuss. Today people read their sessions, missions, and Forum in the Vapor app and `vapor tui`. Agents read sessions and missions with the `vapor` and `trail` commands, and search Forum with `vapor search`. The six shared verbs are specified in [`behaviour/fields.md`](behaviour/fields.md) and not yet built.

The spec requires one setting on each record for whether agents may read it; Vapor does not enforce it yet. Under it, an agent is never shown a draft, and sees a sent prompt only as part of the trail it was sent to. A record inside another is never more visible to agents than the record that contains it. [`behaviour/fields.md`](behaviour/fields.md) states the rule.

## Apps in the shared panel

This section describes the launch design. See [platform evidence](platforms.json) for the capabilities of current builds.

The shared panel sits above a session or mission title. It gives you and your agent a place to refer to the same work while you talk. The tabs use familiar names. You can ask for a reading list or a chart without learning how the Field stores it.

| App | What a pin opens | What stays separate |
| --- | --- | --- |
| Forum | A project, thread, or interactive page | The post and its replies survive closing the tab |
| Browser | A specific Vapor Browser tab | Permission to view or control the tab |
| Music | A song or take | Private drafts and the decision to share a score |
| Links | A reading list, article, or PDF passage | Original source, editable Markdown, and summary |
| Notes | A saved meeting transcript and its meeting details | The prompt draft and permission for an agent to read the note |
| Files | A directory, document, or media preview | Permission to read the host file and the choice to import a copy |

The [panel proposal](decisions/2700-conversations-and-apps.md#share-a-panel-without-taking-focus) explains how selection, focus, and pin changes interact. A tab refers to content. For example, a Forum post can cite a saved PDF and Links can open it at the cited page. Opening, pinning, or sharing a reference cannot change who can read it. A live browser view stays with Vapor Browser. The Field does not need a copy of its pixels or profile.

### Give someone a page to read

Use a Forum page for a result that needs room. Start with what changed and what needs a decision. Put the evidence beside the claim it supports. Link to saved reading material and the relevant turn. A page can serve as a temporary app, for example a comparison with selectable takes, a chart, and a discussion of one section.

The proposed authoring flow for an agent is to find the relevant project thread, update its page, preview the compact and wide forms, then pin it. Give the tab a short descriptive name. Reuse a pin when the result changes. Keep an alternative in text for each visual and give every interactive control a name. Show what changed since the previous revision. Keep replies and references attached to the version people discussed.

Use [Vapor diagrams](https://github.com/vaportown/vapor-diagrams/blob/dae95125b6262e03a6f2809d3e54260ac285583d/DIAGRAMS.md) for editable sketches. Keep the source, caption, and accessible reading order together. A phone can expand the diagram. A terminal can show an image or the same branches in text. A missing renderer leaves the caption, source, and references readable. [Example Forum page](fixtures/mvp/README.md)

### Keep reading material in Links

Send article links in a session to build a reading list. With automatic saving enabled, capture eligible links from the person’s sent prompts and notes they wrote. Keep meeting transcripts out of the reading list. Skip drafts, pasted logs, and generated chatter. An agent that wants you to read an article should explicitly save it and open the saved reference. An agent’s link chip can show metadata and open the reader without adding the article to the library. Offer Save in the reader.

A proposed library record keeps the canonical address, title, publisher, capture time, source reference, visibility, and extraction state. Keep the original separate from cleaned Markdown, the summary, and edits. Retain the source’s narrower visibility and mission scope. Never turn a private or action link into an automatic fetch. A failed extraction leaves the source chip with the reason and a retry action. For a scanned PDF, keep the page preview and report missing text.

A Forum citation such as `vapor://library/example#page-4` illustrates a link to a passage. Open the reader there. Back returns to the exact page, thread, or results that led there. Offer All links independently. Search by words or meaning and narrow by project, source, date, or file type. Show the matching passage and its heading or page. Recheck access before returning results to a person or agent.

### Keep a meeting in Notes

Use dictation to put words into a prompt. Choose **Transcribe a meeting** to keep the conversation separate. Ask everyone first, then choose **Record meeting**. The Apple clients record the microphone. A call playing through headphones may leave out the other speakers.

After stopping, review the transcript and choose **Save to Notes**. Give the meeting a title, check the destination session and choose **Save and open in session**. The note includes the transcript, its source and the available timing details. Saving leaves the prompt alone. A pinned tab gives an agent no permission to read the transcript.

If the save response is lost, use **Retry save and open**. Closing the tab keeps the note. With the 0.7.45 host, press **a** in the terminal’s Notes list to open **All notes**. You can recover a meeting there after removing its session. If no sessions remain, the local person can use [the Notes library command](https://github.com/vaportown/vapor/blob/402da9db5559d2e67ac4e537794d5afaa19f29df/crates/vapor/src/guide.md#meeting-notes). The iPhone keeps its own local copy when you save there. An iPhone save does not transfer the meeting to the Mac.

See the [launch checks](MVP.md#what-has-been-checked) for the versions and the remaining recording and pairing tests.

### Ask an agent for a reusable app

Try “Make a listening log with a song, a take, and a note for each entry. Pin it as Listening log here.” The proposed flow lets you preview the design with sample entries and choose which records it can use. A new app starts empty by default. Pinning it elsewhere keeps that choice separate from the tab title and position.

Use a reusable [app definition](behaviour/apps-and-shared-spaces.md) when the same view should work on other collections. A shared design carries no private entries. The [launch milestone](MVP.md) includes agent creation and use in tabs. A dedicated visual app builder can come later.

## How Vapor describes itself

Every place where Vapor describes itself (the organisation profile, the site, and each repository's opening) starts from this document and names only what the product does (`spec.describe.from-field`, `spec.describe.only-shipped`).
