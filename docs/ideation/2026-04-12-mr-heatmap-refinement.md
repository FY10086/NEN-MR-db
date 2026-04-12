# MR Heatmap Refinement

Date: 2026-04-12
Focus: make the MR sensitivity heatmap look more publication-grade, with R as the preferred implementation path
Status: ideation

## Grounding

The current heatmap is generated in [visualization_app/backend/simple_render.py](/home/charles/MR/visualization/visualization_app/backend/simple_render.py:628) for the R path and [simple_render.py](/home/charles/MR/visualization/visualization_app/backend/simple_render.py:820) for the PIL fallback.

The exported table is built in [simple_render.py](/home/charles/MR/visualization/visualization_app/backend/simple_render.py:1108) with exactly five columns:

- `P`
- `FDR`
- `Heterogeneity`
- `MR Egger`
- `MR-PRESSO`

Each cell currently stores:

- a numeric label
- a precomputed fill color
- a precomputed text color

The current R implementation is a straight `ggplot2` tile matrix with:

- `geom_tile()`
- `geom_text()`
- identity colors
- a small inline note saying gray tiles flag caution

The current frontend copy in [visualization_app/static/eqtl.html](/home/charles/MR/visualization/visualization_app/static/eqtl.html:331) already frames this as a sensitivity-analysis panel, so the visual bar should be closer to a paper figure than to a generic dashboard heatmap.

## What Feels Weak

The current figure is not broken, but it is visually flat.

The biggest issues are:

- all five metrics are treated as if they belonged to the same visual family, even though they mean different things
- tiles are filled directly by color ramps without a stronger grouping language
- the gray "caution" state is informative but visually dead
- the note block looks bolted on rather than integrated
- the typography is serviceable, but not styled like a scientific plate

In plain terms: it reads like a colored spreadsheet, not a publication heatmap.

## Rejected Ideas

- Keep the current layout and only swap in prettier colors.
  Rejected because the main weakness is not only palette; it is structure and semantic grouping.
- Add more gradients and shadows inside the cells.
  Rejected because that would make it more dashboard-like, not more scientific.
- Put every metric on its own custom color ramp with strong saturation.
  Rejected because five loud ramps will compete and become harder to read.
- Replace the heatmap with a clustered unsupervised expression-style heatmap.
  Rejected because the underlying data is not gene-expression matrix data; this is a sensitivity summary table.

## Survivor Ideas

### 1. Paper Plate Heatmap In `ggplot2`
Rank: 1

Keep the matrix layout, but redesign it as a publication plate instead of a dashboard tile grid.

Why it survives:

- It matches the current data shape with minimal backend disruption.
- It keeps the figure easy to export to PNG/PDF.
- It is the cleanest upgrade path if you prefer staying in base `ggplot2`.

What it would change:

- tighter, more even tile spacing
- cleaner typography and metric headers
- muted cell palette with stronger neutral handling
- integrated legend rather than the current note badge
- optional row strip or subtle side annotation for flagged genes

Best fit:

- if you want a better figure quickly without changing data contracts

### 2. Two-Semantic-Band Heatmap
Rank: 2

Split the five metrics into two visual groups:

- significance band: `P`, `FDR`
- robustness band: `Heterogeneity`, `MR Egger`, `MR-PRESSO`

Why it survives:

- This is the main semantic distinction already present in the thresholds.
- It would make the figure easier to parse immediately.
- It creates structure without needing clustering.

What it would change:

- a gap, separator, or background block between the two bands
- shared palette logic inside each band
- band headers instead of treating all columns as peers

Best fit:

- if your goal is "looks more scientific and easier to read" rather than merely prettier

### 3. Discrete-State Heatmap Instead Of Continuous Ramps
Rank: 3

Convert each metric into a small number of meaningful states instead of coloring by a continuous interpolation.

Example direction:

- `P` / `FDR`: pass, borderline, fail
- robustness metrics: acceptable, caution, fail

Why it survives:

- Your current decision logic is already threshold-driven.
- Continuous ramps imply precision that may not matter visually here.
- Discrete states would make the figure cleaner and more publication-like.

What it would change:

- fewer colors
- stronger legend semantics
- easier cross-row comparison

Risk:

- you lose some nuance compared with showing a gradient across values

### 4. `ComplexHeatmap` With Column Annotations
Rank: 4

Use `ComplexHeatmap` in R, but not for clustering. Use it as a layout engine for a better scientific matrix figure.

Why it survives:

- `ComplexHeatmap` is stronger than raw `ggplot2` for fine control of annotations, legends, banding, and labels
- it handles publication layout well
- you can keep rows in ranked order instead of clustering them

What it would change:

- cleaner legends
- stronger control over row names / column names / annotations
- top annotations for metric groups
- easier future extension if you later add more metrics

Risk:

- implementation complexity is higher than the current `ggplot2` path
- styling consistency with the rest of the export pipeline needs more care

Best fit:

- if you want the highest ceiling and are comfortable writing more R

### 5. Hybrid Numeric Overlay
Rank: 5

Keep numeric values inside cells, but demote them so color/state carries the figure and numbers act as secondary detail.

Why it survives:

- right now the numbers visually fight the color tiles
- most readers scan the pattern first, then inspect values

What it would change:

- smaller, calmer text
- perhaps show numbers only for non-neutral cells
- possibly omit leading zero and reduce decimal noise

Best fit:

- if you want the figure to read as a figure first and a table second

## Recommended Direction

The strongest combined direction is:

1. keep the matrix format
2. redesign it in R as a publication-style plate
3. split columns into two semantic bands
4. strongly consider discrete states over the current continuous ramps

If you want the fastest good result, use `ggplot2`.

If you want the best long-term result, use `ComplexHeatmap` but keep row order fixed and avoid pretending this is an expression clustering plot.

## Practical Recommendation For This Project

For this repository specifically, I would recommend this order:

### Phase A: Better `ggplot2` Heatmap

Implement a new R renderer with:

- subtler paper-like fills
- grouped metric headers
- a real legend
- smaller numeric overlays
- better neutral/caution cells

This should already make the panel look much better.

### Phase B: Decide Whether To Jump To `ComplexHeatmap`

Only after seeing Phase A:

- if the figure still feels constrained, then migrate to `ComplexHeatmap`
- otherwise keep the simpler `ggplot2` path

## What I Would Do Next

If this moves into `ce:brainstorm`, I would turn it into one concrete spec with:

- exact visual semantics for the five metrics
- decision on continuous vs discrete color logic
- a target palette
- one `ggplot2` version and one `ComplexHeatmap` version outline
- explicit rules for legend, text overlay, and neutral cells

## Follow-up: Why The First Pass Still Feels Unchanged

Date: 2026-04-12
Focus: user feedback after the first implementation pass: "it still looks mostly unchanged, just with a divider in the middle"

### New Grounding

That reaction is correct.

The first pass improved semantics more than appearance:

- the figure still uses the same rectangular tile grid
- the cell bodies still dominate the composition
- the numeric labels are still present in every cell
- the new band split is visible, but it does not fundamentally change the figure silhouette

So although the logic changed, the visual archetype did not. It still reads as a heatmap-table hybrid.

### Rejected Follow-up Ideas

- Keep iterating with only palette tweaks.
  Rejected because this will continue to produce "same figure, different colors."
- Add stronger separators and heavier legends.
  Rejected because that would emphasize scaffolding rather than improve the chart itself.
- Keep full-value overlays at the current scale and weight.
  Rejected because the numbers still fight the shape of the figure.

### Stronger Survivor Ideas

#### 6. Split Fill And Value Roles More Aggressively
Rank: 2

Keep numbers, but demote them much more:

- smaller type
- lower contrast
- maybe only centered for non-neutral cells

Why it survives:

- It would let the matrix read as a visual pattern first.
- It is still compatible with the current layout.

#### 7. Replace Flat Tiles With Scientific Plates
Rank: 1

Stop drawing every cell as a standard dashboard tile. Instead, draw cells more like small scientific plates:

- pale paper cell background
- an inset colored band, bar, or capsule carrying the metric state
- the number sits beneath or beside the mark, not as the main content

Why it survives:

- This would actually change the figure silhouette.
- It preserves the matrix structure while making the result feel much less like a generic heatmap.
- It gives room for significance and robustness columns to have different mark treatments.

#### 8. Use Different Mark Types By Band
Rank: 3

Do not force the left and right bands to encode information with the exact same visual primitive.

Example direction:

- `P/FDR`: color bar or intensity strip
- robustness metrics: capsule badges or discrete blocks

Why it survives:

- The two bands represent different semantics, so they do not need identical cell grammar.
- This would make the split feel meaningful instead of merely structural.

#### 9. Move To A Dot-Matrix / Capsule-Matrix Hybrid
Rank: 4

Replace large filled tiles with smaller centered marks:

- dots, capsules, or rounded lozenges
- subtle row background
- value labels as secondary annotations

Why it survives:

- It would make the figure much lighter and more publication-like.
- It is one of the clearest ways to stop looking like a spreadsheet.

Risk:

- It is a more substantial redraw than the first pass.

## Updated Recommendation

If the goal is a visibly different and better figure, the next move should **not** be another round of heatmap-color tuning.

The strongest direction is:

1. keep the same rows and columns
2. abandon the full-cell dashboard tile look
3. move to a plate/capsule/dot style where the mark carries the state and the number becomes secondary

In plain terms: the next improvement has to change the figure's visual grammar, not just its grouping.
