# 0512. Field views support packed grid and infinite canvas layout modes

## Status

superseded by 0513

## Context

Decision 0507 defined Field views as core records on a non-overlapping packed grid, while `ui.compose.layouts` requires `vapor-ui` to compose catalog components into dashboards, control panels, and infinite canvases. On 2026-12-13, the owner confirmed openness to infinite canvas layouts alongside packed grids.

Allowing both layouts without duplicating widget contracts, named-query bindings, or storage schemas requires one shared placement model with deterministic convergence across hosts and a single fallback ordering for compact and terminal surfaces.

## Decision

Give every Field view `ViewDescription` (`ui.view.document+3`) a declared `layout_mode` of `"grid"` (default) or `"canvas"` (opt-in), validated by the zero-I/O `vapor-ui` catalog validator linked into both `vapord` and `vapor-app-core` (`ui.catalog.daemon-version+2`). Both modes share the exact same widget catalog, zero-or-more named-query bindings, `0502` typed edit operations, and atomic per-widget placement rows.

- **`grid` mode (default):** Keeps all of decision 0507 unchanged: packed, non-overlapping grid per size class with deterministic push-then-pack normalization on read, responsive reflow, and direct terminal grid/table rendering.
- **`canvas` mode (opt-in):** Stores each widget's placement as one atomic integer tuple `(x, y, w, h, z)` in logical world units (`i32` points at 1.0x zoom, never floating-point coordinates) so concurrent merges never tear coordinates across hosts. Overlap is permitted, and stacking order converges deterministically on `(z, hlc, host_id, element_id)`.
- **Compact and terminal fallback:** Compute one deterministic fallback sort order inside `vapor-app-core` (bucketed `(y / row_bucket, x, element_id)`) so iOS, Android, and `vapor tui` render canvas views in the exact same ordered list or inspector layout and state that spatial layout is shown as a list.
- **Mode switching:** Switching a view between `grid` and `canvas` is a typed operation that preserves all widget bindings and computes an initial non-overlapping placement in the target mode.

## Alternatives

- Keep only packed grids and refuse infinite canvas views. Rejected because the owner explicitly supports infinite canvas layouts alongside dashboards.
- Store floating-point canvas coordinates or separate `x` and `y` fields. Rejected because float rounding and split-field LWW merges diverge across platforms.
- Let each native surface invent its own canvas-to-list fallback order. Rejected because iOS, Android, and terminal surfaces would show widgets in inconsistent orders.

## Consequences

- `field.grid.no-overlap` and `field.sync.converge` advance to version `+2` to scope non-overlap to `grid` mode and require deterministic coordinate and stacking convergence in `canvas` mode.
- Both layout modes reuse one widget catalog and one `vapor-app-core` normalization layer.

### Open risks

- Implementing pan/zoom infinite canvas gestures across SwiftUI, WinUI 3, and GTK4 adds native surface work; desktop parity for `grid` mode should ship before full 2D canvas gestures on every OS.
