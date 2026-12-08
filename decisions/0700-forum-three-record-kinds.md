# 0700. Forum stores three record kinds

## Status

proposed

## Context

Forum today has five record types in six tables, each with its own write path. They drifted apart: two code paths disagree about which work item states are active, and none of the types can be shown as a team chat or a ranked forum. The owner asks for Forum's own abstractions to "stay simple and atomic", and for one store that can look like a tracker, a chat, or a forum.

## Decision

Forum stores three record kinds. A space is a named place that holds posts, and its id is derived from its key, so two devices that create the same space offline converge. A post is the one kind of content: a reply, a work item, a question, a decision, and a chat message are all posts, with an optional parent, state, and holder. A relation is a typed pointer from a record to anything Vapor can name, with an id derived from its content. Each post's kind names a shape: data that lists the states the post moves through, who may make each move, and its properties. Four shapes ship, and a shape a person or an agent adds is itself a post.

The pointer is called a relation so that "link" keeps one meaning: a link inside rendered text.

## Alternatives

Keep the five types and add columns: each new experience would need a sixth type. Store one kind only, with spaces and relations written as posts: a relation written as a post merges field by field and can conflict, where a relation with a content-derived id cannot. Let plugins define typed tables of their own as the normal route: that is the route the owner wants to make unnecessary. Compile shapes into the daemon: a new kind of post would need a release.

## Consequences

Shape validation runs on every write. Queries filter on kind and state, so those columns are indexed. Old data needs a mapping into the new records, which decision 0707 covers. A thread, a channel, and a board are presentations of these records, not stored types.
