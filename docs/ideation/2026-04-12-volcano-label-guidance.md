# Volcano Label Guidance

Date: 2026-04-12
Focus: tighten MR volcano labels so only 5 genes per side display and labels hug their points
Status: ideation

## Grounding

Current behavior (`visualization_app/backend/simple_render.py`: `_assign_volcano_side_labels`, `_draw_volcano_asinh_x_ticks`, `add_label_layer`) assigns up to 5 each side from both `auto` and `highlight` sets, then uses `geom_label_repel`/PIL to draw labels with long leader lines. The resulting labels frequently drift far from their anchor points, and every label gets a visible line whether it needs one or not.

## Raw Direction Summary

We keep the circular volcano layout, but we:

1. enforce a hard cap of 5 labels per side (counting both auto and highlight)
2. position labels adjacent to their points with minimal offsets (nudge_x ≈ β offset, nudge_y small), drop long leader lines unless necessary
3. let the point itself remain the anchor; label geometry should not drive knotty spacing nor produce long connectors

## Rejected Ideas

- Hide highlight labels when there are more than 5 hits per side.
  Rejected because highlight genes should still be visible; instead prioritize highlight labels in the 5-slot budget.
- Replace labels with a separate legend table.
  That defeats the point of annotating it directly on the volcano.
- Switch to a tooltip-only strategy.
  Tooltips are not exposed in exported PNG/PDF/SVG.

## Survivor Ideas

### 1. Tight Label Budget
Rank: 1

Limit each side to a maximum of 5 labels and choose priority order: highlight genes first, then top auto hits. If more than 5 candidates exist, drop the lowest-ranked ones quietly.

Why it survives:

- Eliminates the “too many labels” signal without removing the essential highlighted genes.
- Papercraft-friendly: exports remain clean and printable.

What it would change:

- `_assign_volcano_side_labels` selects only the first 5 valid indices per side.
- Later calls align labels to points instead of redistributing them further away.

### 2. Anchor-Nudged Labels (No Long Lines)
Rank: 2

Place labels by nudging from the point coordinate rather than redefining the label coordinate itself, and avoid drawing long connector lines. When a line is necessary (due to overlap), keep it short and subtle.

Why it survives:

- Keeps labels visually close to the point they annotate.
- Lines remain available for tip-of-needle cases, but default layout is tight.

What it would change:

- R `geom_label_repel` uses `nudge_x`/`nudge_y` rather than `label_x`.
- PIL fallback draws labels using the point coordinate plus small offsets, and the leader line is drawn only when the label is offset more than a defined threshold.
- `_assign_volcano_side_labels` maintains minimal horizontal offset and constrained vertical spacing.

### 3. Shared Label Lane
Rank: 3

Create invisible “lanes” left and right of the plot to anchor the 5 labels, keeping their vertical order synchronized with point y-values.

Why it survives:

- Avoids label crowding while keeping them near the point magnitude.
- Makes it easier to control overlap.

What it would change:

- Label x-position is fixed just outside the plotting area; y-positions follow the point order.
- Leader lines, if drawn, are very short and could be optional.

Risk:

- Might feel too rigid if the point order differs from the visual expectation.

## Recommendation

Execute **Idea 1 + Idea 2**:

1. Hold a 5-label-per-side budget with highlight priority.
2. Anchor each label to its point with minimal nudge, and drop the long connector lines unless a forced nudge beyond the threshold is required.

This keeps the figure readable even when there are many highlighted genes, maintains the published export behavior, and aligns the labels with their points both visually and semantically while keeping the existing architecture.
