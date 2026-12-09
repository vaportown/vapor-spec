# 1300. The Field is the person's whole body of work

## Status

proposed

## Context

"Field" first named a reshapeable grid of widgets on Vapor state, and then also the panel beside a session or a mission. The owner's later text on 2026-12-08 makes the Field everything a person and their agents have done and kept in Vapor, browsable by both, and the idea every description of Vapor starts from.

## Decision

"Field" takes the new meaning. The grid becomes a Field view, and the panel becomes the Field panel. Statement ids keep their `field.` segment, and the statements that used the older senses change one word each, at the same version, as wording-only edits.

## Alternatives

- A new word for the whole body of work. It would contradict the owner's naming.
- A new word for the grid, such as lens or board. "Board" is refused for Forum and the Field, and a word the owner did not choose is worse than a compound of the owner's word.

## Consequences

- Nothing is built under the older senses, so no stored record or command needs a migration or an alias. The command and the record kind of Field views take their new names before they are built.
- Decision records written before this one use "Field" in an older sense and keep their text. Read them by the note on the glossary entry.
- Decision 0507 stands as a decision about Field views.
- Product copy may say "your Field".
