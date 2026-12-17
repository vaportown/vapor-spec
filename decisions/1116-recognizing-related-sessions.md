# 1116. Recognize related sessions as the grid changes

## Status

proposed

## Context

In the [invoice example](../fixtures/session-grid/README.md), two sessions export invoices. One produces a spreadsheet and the other prepares a printout. Someone who remembers the subject needs to spot both and recognize which one they left open.

## Decision

Show the [open sessions](1115-finding-an-open-session.md) immediately. Map can group them by project and title while it waits for the local model. Indicate which method shaped the displayed order. A model installed on the Mac may be busy with another request.

An embedding represents the subject of a short piece of text as a vector. Compare permitted text for open sessions on the Mac, even on battery in Low Power Mode. Limit each pass and cancel work when the person leaves Map or the window becomes inactive. The [search restrictions](1204-search-local-embedding.md) continue to apply to indexing and backfill.

Use a shared colour to connect the two invoice avatars. Each keeps its own shape across changes of subject, size, and order. Keep the state glyph separate so a question stands out in either session. Derive the colour locally and leave it out of [synced session art](1612-session-facets-leave-by-an-allow-list.md).

Keep the invoice sessions together in reading order, respecting pins and positions the person chose. Give their outlines and avatars the same colour. Show a key with the topic name and number of matching sessions. Let the person reach the group from the key without changing the filter. At narrow widths, keep the names one action away. Include the name when reading a cell with VoiceOver.

Choose short names on the Mac from permitted titles, summaries, and project names. Use a numbered label when those words cannot distinguish a group. When access changes, discard names along with their underlying groups. Show the key only while topics contribute to the grid. Keep Recent in date order and distinguish project colours from topic outlines.

Zoom changes how many cells fit. Keep the selection on the same host and session, preserve the draft, and offer a return to automatic sizing. Keep the [size preference on this device](1112-panel-sizes-on-the-device.md).

## Alternatives

A colour chosen from the session identifier distinguishes the exports without showing what they share. Redrawing both avatars from their titles makes them harder to follow after a title change. Shrinking the grid to icons hides the result that distinguishes the spreadsheet from the printout.

## Consequences

Compare the same snapshots at narrow and wide sizes with the model available and busy. Zoom while the music session asks a question. Withdraw access to an invoice summary during a pass and check that a late result cannot restore its name, colour, or position.

Put two linked titles in successive rows of Recent. Check that both links open the intended target and that the cells keep the same gap as their neighbours.
