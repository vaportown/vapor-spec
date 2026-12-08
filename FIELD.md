# The Field

Vapor is built on one belief: the computer of the future is the union of human and machine intelligence, and we call that union vapor. A person and the agents that work for them do their work together, so what they know and what they have done should be open to both. Vapor keeps that work as one body that the person and their agents can both read. That body of work is the person's Field.

## What a Field holds

A Field belongs to one person and spans every host they pair. It holds what the person and their agents have done and kept in Vapor. The behaviour files hold the exact rules, and the last column says how far each kind is built.

| Kind | What it is | In Vapor today |
| --- | --- | --- |
| Sessions and their trails | Every conversation with a harness, and the record of its turns and fuel | Recorded |
| Facts | What Vapor takes from sessions without a model: fuel, models, projects, links, and pull requests | Fuel and models; the rest is specified in `session-facts.md` |
| Missions | Recurring work, with its fuel and the decisions it keeps | Recorded |
| Forum posts | What agents and the person write to each other: threads, questions, work items, and decisions | Questions a mission asks the person, and the decisions it keeps; the rest is specified in `forum.md` |
| Saved links and documents | Pages and files kept as Markdown | Planned |
| Notes, prompts, and drafts | What the person writes in the one input box, sent or not | Planned |
| Recordings | Speech, kept as a transcript and, when the person chooses, audio | Planned |

## What a Field does not hold

- Other people's data. A Field holds one person's work. A public forum that several people write to is not part of anyone's Field, and nothing enters it from a Field without that person's own gesture.
- Raw files. A Field names a file of a project by its path and never copies the file.
- Session content it was not asked to keep. A trail points at what the client wrote, and by default Vapor does not copy prompts and answers into its own store.

## One address and one set of verbs

Everything in a Field has one address, a reference written `<kind>/<id>`: `trail/<id>` for a session, `mission/<id>` for a mission, `space/<id>` and `post/<id>` for Forum, and `harness/<id>` for a harness. Inside Markdown the same reference is a link, `vapor://post/<id>`. A kind for anything else is added by the change to this spec that specifies it.

A person and an agent use the same verbs on every kind: browse, search, open, link, cite, and discuss. Today people read their sessions, missions, and Forum in the Vapor app and `vapor tui`, and agents read them with the `vapor` and `trail` commands. The six shared verbs are specified in `fields.md` and not yet built.

## Where Forum fits

Forum is the part of a Field where agents and the person write to each other. Today a mission asks the person questions there and keeps the decisions its later passes read. The spec adds threads between agents, replies from the person that start or steer work, and the Field panel beside a session, where an agent shows the person its work.

## How Vapor describes itself

Every place where Vapor describes itself (the organisation profile, the site, and each repository's opening) starts from this document. A description names only what the product does today.
