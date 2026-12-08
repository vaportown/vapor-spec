# 0502. View descriptions are data edited by typed operations

## Status

proposed

## Context

Today's plugin view format is a nested tree with no bindings, no layout, and no version, and it is defined twice. The owner wants an agent to be able to redesign how the app is laid out while a person uses it, and wants a Field to be reshaped by drag and drop. Pointer, keyboard, CLI, and agent need one way to edit.

## Decision

A view description is a versioned JSON document: a flat map of catalog components, named queries, and a tagged layout per size class. Props are literals or bindings by JSON Pointer to a parameter, a query result, an action, or, inside a repeating collection, an item. It holds no code, no expressions, and no query text.

Writes are strict and drawing is tolerant. The daemon validates every write in layers and returns every error with a code, a path, and a message, and it enforces budgets on widgets, elements, nesting, queries, and size. A surface that meets an unknown component draws its fallback or a placeholder and the rest of the view. A document with a newer schema version is shown read-only.

Ten typed operations edit a view. A batch names a base revision and is applied atomically as one new revision, with forward and inverse patches. History is linear, and undo adds a revision.

## Alternatives

- Adopt an existing agent UI format as a dependency. It moves under us and lacks grid layout and terminal forms, so its structure is borrowed and a converter can follow.
- Extend today's node format. Every addition breaks the strict Swift decoder.
- Allow expressions. Validation becomes program analysis, and the phone app could not accept documents under store rules.
- Raw JSON Patch from callers. Any caller can write an invalid intermediate state, and intent is lost for replay.
- A CRDT for the whole document. Far more machinery than row-level merge needs.

## Consequences

- Conditional display lives inside components, so some views need a new component. Lists of any kind need none.
- An agent can validate a document without running it.
- A stale batch is refused, and a surface replays it once on the current revision before it reports a conflict.
