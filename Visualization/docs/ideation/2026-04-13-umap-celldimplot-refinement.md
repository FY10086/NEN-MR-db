# UMAP Celltype Plot Refinement

Date: 2026-04-13
Focus: clarify the current UMAP celltype rendering path and identify the strongest improvements by borrowing from `CellDimPlot`-style point size and color behavior
Status: ideation

## Grounding

The currently displayed UMAP plots are rendered on the backend, not in the browser.

### Current code path

- data assembly: `visualization_app/backend/api.py`
- plot dispatch for `celltype`: `visualization_app/backend/api.py`
  - `_render_gene_plot(...)`
  - `render_single_cell_categorical_figure(...)`
- categorical UMAP rendering: `visualization_app/backend/simple_render.py`
  - `render_single_cell_categorical_figure(...)`
- PIL fallback categorical rendering: `visualization_app/backend/simple_render.py`
  - `render_categorical_plot_png(...)`

### How the current `celltype` plot works

For `plot_name == "celltype"`:

1. the backend builds a filtered atlas frame containing `umap_1`, `umap_2`, `celltype`, and optional `is_selected`
2. the renderer tries to use an R figure
3. if the R step fails, it falls back to a Python/PIL renderer

### Current R behavior

In `render_single_cell_categorical_figure(...)`:

- if there is no selected celltype:
  - `ggplot(..., colour = group_value)`
  - `geom_point(size = 0.20, alpha = 0.92)`
  - colors come from:
    - `ggsci::scale_color_d3("category20")` when `ggsci` is available
    - otherwise `scale_color_hue()`
- if a specific celltype is selected:
  - all cells are first drawn as gray background points
  - selected cells are then overlaid in red `#A50F15`
  - background layer: `size = 0.10`, `alpha = 0.28`
  - foreground layer: `size = 0.18`, `alpha = 0.60`

### Current PIL fallback behavior

In `render_categorical_plot_png(...)`:

- categories are converted to strings and sorted
- colors come from the fixed backend `PALETTE`
- each point is drawn as a filled circle with radius `3`
- there is no alpha scaling
- there is no density-aware or purity-aware ordering

So the current categorical UMAP view is basically a straightforward colored scatter plot.

## External grounding from `CellDimPlot`

`CellDimPlot` documentation from `scop` / `scplotter` exposes a few design signals that matter here:

- explicit `pt.size`
- explicit `pt.alpha`
- `palette`
- `bg_color`
- support for `cells.highlight`
- support for `order`
- support for adding density / marks / labels

These are relevant because the current implementation only partially matches that style:

- it has point size and alpha, but only as hard-coded constants
- it lacks a stable palette strategy tuned for cell types
- it lacks point ordering control
- it lacks a background-vs-foreground strategy for all-celltype view
- it does not account for local contamination or low-purity outlier cells

## What Feels Weak Now

The current celltype UMAP is readable, but it is easy for scattered minority points to visually intrude into neighboring clusters.

The main causes are:

- all cell types are drawn with similar emphasis
- there is no local-density or local-purity suppression
- points are not deliberately ordered to preserve cluster readability
- the palette is generic categorical color, not tuned for high-cardinality celltype maps
- the PIL fallback is much cruder than the R path

In plain terms: the plot colors categories, but it does not curate the visual hierarchy of points.

## Rejected Ideas

- Only make the points larger.
  Rejected because larger points will usually increase contamination and overlap.
- Only swap in a prettier palette.
  Rejected because the biggest readability problem is point hierarchy, not just color choice.
- Blur or remove scattered cells entirely.
  Rejected because those cells may be biologically real and should not be deleted from the view.
- Switch to filled hulls or cluster outlines as the primary fix.
  Rejected because the user asked specifically to improve the cell points, not replace them with region marks.

## Survivor Ideas

### 1. Smaller Base Points + Ordered Foreground Drawing
Rank: 1

Adopt a `CellDimPlot`-like point strategy:

- reduce global point size
- slightly reduce alpha
- deliberately draw low-priority points first and cluster-core points later

Why it survives:

- It is the smallest change with the highest probability of visibly improving cluster readability.
- It directly addresses overplotting and point burial.
- It matches how dimensional plots are often improved in Seurat/scRNA plotting workflows.

What it would change:

- point size becomes closer to a publication UMAP
- cluster cores stay visible
- peripheral contaminants stop dominating the view

### 2. Purity-Aware Point Weighting
Rank: 2

Compute a simple local neighborhood purity score per cell and use it to control point emphasis.

Example direction:

- cells surrounded mostly by the same celltype:
  - normal size
  - normal alpha
- cells embedded in other celltype neighborhoods:
  - smaller size
  - lower alpha

Why it survives:

- This is the most direct answer to "reduce the effect of scattered cell types mixing into other clusters."
- It does not remove cells; it only makes likely contaminants less visually dominant.
- It can be implemented in both R and Python without changing the API surface.

Risk:

- if tuned too aggressively, real transitional states may become under-emphasized

### 3. Celltype Palette Upgrade With Stable Mapping
Rank: 3

Move away from generic fallback hues and use a stable high-cardinality celltype palette inspired by `CellDimPlot` usage.

Why it survives:

- current `category20` / `scale_color_hue()` is functional but generic
- stable mapping matters when users compare organs and subsets across views
- softer but distinct colors reduce color vibration in dense UMAPs

What it would change:

- consistent color assignment for repeated cell types
- less harsh collision between neighboring categories
- better legibility in legends and exports

Constraint:

- the palette should remain distinguishable for many cell types without becoming neon

### 4. Two-Pass All-Celltype Rendering
Rank: 4

For the full celltype view, do not draw everything in one identical layer.

Example direction:

- background pass: all points in very light gray or desaturated category color
- foreground pass: same-type core points with true category color

Why it survives:

- This borrows the useful background-vs-highlight logic already used in the selected-celltype mode.
- It makes the full view less chaotic while preserving all cells.

Risk:

- if the background pass is too strong, the plot may look muddy

### 5. Better Fallback Parity
Rank: 5

Upgrade the PIL fallback so it follows the same point-size and ordering logic as the R path.

Why it survives:

- otherwise the browser can still show a visibly inferior plot whenever R rendering is unavailable
- current fallback is materially cruder than the R figure

## Recommended Direction

The strongest combined direction is:

1. reduce point size
2. introduce deliberate point ordering
3. add purity-aware de-emphasis for scattered cells
4. replace the generic palette with a stable celltype palette

This is the best match to the user request because it improves the points themselves rather than decorating the plot around them.

## Practical Recommendation For This Repository

The implementation order I would recommend is:

### Phase A

Update the R `celltype` categorical plot to:

- use a smaller default point size
- use a curated stable palette
- draw likely low-purity scatter first and likely cluster-core cells last

### Phase B

Add local-purity-based size/alpha modulation so scattered minority points become visually quieter.

### Phase C

Bring the PIL fallback closer to the same logic.

## Sources

- `CellDimPlot` docs from `scop`: https://mengxu98.github.io/scop/reference/CellDimPlot.html
- `CellDimPlot` docs from `scplotter`: https://pwwang.github.io/scplotter/reference/CellDimPlot.html
- `plotthis::DimPlot` docs: https://pwwang.github.io/plotthis/reference/dimplot.html
