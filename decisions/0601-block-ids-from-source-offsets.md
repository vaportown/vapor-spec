# 0601. Block ids from UTF-8 source offsets

## Status

proposed

## Context

Surfaces key views, layout caches, and scroll anchors by block. Block ids must survive appends while text streams in, must not depend on how a stream was divided, and must agree between the terminal and Swift. The daemon attaches facts such as confirmed file references to source ranges, and it counts in UTF-8.

## Decision

A top-level block's id is the UTF-8 byte offset where it starts. A nested block's id is its parent's id and its index path. Every range is measured in UTF-8 bytes. Apple surfaces read a derived UTF-16 range beside each UTF-8 range to build attributed strings. Once the core marks a block final, later appends never change it or its id.

## Alternatives

- A counter per document depends on the order of appends, so two machines disagree.
- A content hash changes while a block streams and collides for repeated blocks.
- UTF-16 as the unit on Apple surfaces gives Swift different ids and ranges from the terminal for the same body, and forces a conversion of every annotation.

## Consequences

- Ids are stable under appends, which covers every timeline body.
- An edited document, such as a draft, gets new ids after the edit point, which suits a preview.
- The golden corpus pins both ranges.
