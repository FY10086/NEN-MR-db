# MR Heatmap Requirements

Date: 2026-04-12
Status: brainstormed
Scope: refine the MR sensitivity heatmap in `visualization_app/backend/simple_render.py`

## Goal

Replace the current dashboard-like heatmap with a more publication-style figure that is easier to read and better matches the scientific character of the portal.

The figure should still summarize the same five MR sensitivity metrics for a selected set of genes, but it should read as a scientific plate rather than a colored spreadsheet.

## Chosen Direction

The heatmap should use a **two-band publication layout**:

- **Significance band**: `P`, `FDR`
- **Robustness band**: `Heterogeneity`, `MR Egger`, `MR-PRESSO`

This split should be visually explicit so a reader can immediately understand that the left side answers "is it significant?" while the right side answers "does it look robust?"

## Core Visual Requirements

### 1. Publication-Style Heatmap

The figure should keep a matrix layout, but the styling should feel closer to a paper figure than a dashboard widget.

Expected qualities:

- restrained palette
- cleaner spacing
- lighter visual noise
- more deliberate hierarchy in headers, cells, and legend

### 2. Two Semantic Bands

The five metric columns must be grouped into two visual zones:

- left zone for significance
- right zone for robustness

This grouping can be expressed with a gap, section label, subtle band header, or another light-touch structural cue.

The figure should not treat all five columns as one flat set of peers.

### 3. Numeric Values Stay Visible But Secondary

Cell values should remain visible inside the tiles, but they should be visually subordinate to the color/state pattern.

Expected behavior:

- keep values in-cell
- reduce their visual weight compared with the current version
- the reader should first perceive the band-level pattern, then inspect exact values

### 4. Mixed Color Logic

The figure should use mixed encoding:

- `P` and `FDR` should use a **continuous scale**
- `Heterogeneity`, `MR Egger`, and `MR-PRESSO` should use **discrete states**

This reflects the different reading modes of the metrics:

- significance metrics benefit from graded strength
- robustness metrics are more naturally read as pass/caution/fail style states

### 5. Neutral And Caution States Must Look Intentional

Current gray cells feel like fallback styling. In the revised figure, neutral or caution states should look deliberate and integrated into the figure's legend system.

The figure should avoid any cells that read like unstyled placeholders.

## Non-Goals

- Do not turn this into an expression clustering heatmap
- Do not reorder genes by clustering
- Do not add a visually loud dashboard treatment
- Do not remove the underlying five metrics
- Do not remove in-cell values entirely

## Constraints

- Prefer an R implementation first
- Keep export compatibility with PNG and PDF
- Preserve the current data scope and metric set
- The fallback renderer may remain simpler, but the R path should define the target visual quality

## Success Criteria

The redesign is successful if:

- the figure immediately reads as two grouped analytical bands
- the figure feels publication-grade rather than dashboard-grade
- the numeric values remain available without dominating the picture
- significance and robustness are easier to distinguish at a glance
- neutral / caution cells look intentional rather than washed out

## Next Step

The next step is a `ce:work` implementation pass that updates the R heatmap renderer first and uses this document as the visual target.
