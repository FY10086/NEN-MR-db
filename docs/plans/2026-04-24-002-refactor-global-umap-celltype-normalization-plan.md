---
title: "refactor: Keep Global UMAP and normalize NK celltype"
type: refactor
status: active
date: 2026-04-24
supersedes: docs/plans/2026-04-24-001-feat-auto-subset-umap-plan.md
---

# refactor: Keep Global UMAP and normalize NK celltype

## Overview

Current decision: do not recompute PCA, neighbors, or UMAP for selected celltype subsets. The single-cell gene page should continue rendering all UMAP-based panels from the existing atlas `X_umap` coordinates.

The remaining change is to normalize the celltype annotation exposed by the app so `Natural killer cell` is treated as `CD8 T cell` for filtering, legends, and rendered celltype plots.

## Problem Frame

The previous plan explored automatic Subset UMAP for selections below 40,000 cells. That is now out of scope. The updated goal is lower risk and more MVP-aligned: preserve the established Global UMAP behavior and adjust the app's celltype label contract so NK no longer appears as a separate displayed celltype.

This avoids new dimensionality-reduction dependencies, asynchronous compute behavior, persistent layout caches, and frontend mode complexity.

## Requirements Trace

- R1. Keep all UMAP plots on existing atlas `X_umap`; no subset dimensionality reduction.
- R2. Normalize `Natural killer cell` to `CD8 T cell` in the app-level celltype source.
- R3. Ensure celltype filter options no longer expose NK as a separate option when the source dataset contains `Natural killer cell`.
- R4. Ensure plot filtering and legends use the normalized celltype labels consistently.
- R5. Keep existing frontend layout and API routes unchanged.
- R6. Update tests and docs to reflect the no-redimensioning decision.

## Scope Boundaries

- Do not add Subset UMAP computation, job state, or disk coordinate cache.
- Do not alter the h5ad file on disk.
- Do not change raw biological source columns globally; normalization should happen at the visualization app boundary.
- Do not change frontend layout, filter control structure, or image loading behavior.
- Do not change feature, density, organ, status, status comparison, MR, or trait-MR plot semantics except where they consume the normalized celltype filter.

## Context & Research

### Relevant Code and Patterns

- `visualization_app/backend/atlas_store.py` builds the gene plot frame and maps source obs celltype columns into the app-level `celltype` field.
- `visualization_app/backend/api.py` exposes gene context options, applies celltype filters, and renders the celltype plot through existing global UMAP coordinates.
- `visualization_app/backend/mr_catalog.py` resolves the preferred celltype source column.
- `visualization_app/backend/single_cell_render.py` renders categorical plots from the already-assembled frame.
- `tests/test_api_smoke.py` and `tests/test_atlas_store_contract.py` contain h5ad fixtures that should cover the normalized label contract.

### Institutional Learnings

- `AGENT.md` says to do MVP first, introduce one major change per iteration, and avoid unnecessary full-scope design.
- `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md` shows NK is small at 907 cells, but the current decision is to avoid redimensioning rather than add compute complexity.

## Key Technical Decisions

- Normalize at the app boundary: convert `Natural killer cell` to `CD8 T cell` when constructing app-facing celltype values, not by editing h5ad data.
- Keep Global UMAP only: use existing `umap_1` and `umap_2` from `X_umap` for all plots.
- Keep API routes stable: existing `/api/gene/{gene}/context` and `/api/gene/{gene}/plots/celltype.png` continue to serve the same shapes and formats.
- Use a small explicit mapping: start with only `Natural killer cell -> CD8 T cell` to avoid hidden broad relabeling.

## Implementation Units

- [x] **Unit 1: Add app-level celltype normalization**

**Goal:** Ensure the app-facing `celltype` field maps NK to CD8 while preserving other labels.

**Requirements:** R1, R2, R4

**Dependencies:** None

**Files:**
- Modify: `visualization_app/backend/atlas_store.py`
- Test: `tests/test_atlas_store_contract.py`

**Approach:**
- Add a small normalization helper for app-facing celltype labels.
- Apply it when `get_gene_plot_frame()` builds the `"celltype"` series.
- Keep the original source obs column untouched in `get_obs_frame()`.
- Do not modify UMAP coordinate access or rendering coordinates.

**Patterns to follow:**
- Existing `_series_or_unknown()` helper and gene plot frame assembly in `visualization_app/backend/atlas_store.py`.

**Test scenarios:**
- Happy path: a fixture containing `Natural killer cell` returns `CD8 T cell` in the app-facing gene plot frame.
- Happy path: existing `CD8 T cell` values remain `CD8 T cell`.
- Edge case: unrelated labels and missing values remain unchanged or become `Unknown` according to existing behavior.

**Verification:**
- App-facing frame has no separate NK label when NK is present in source data.

- [x] **Unit 2: Normalize gene context celltype options**

**Goal:** Ensure the celltype selector options use the same normalized labels as plot filtering.

**Requirements:** R2, R3, R5

**Dependencies:** Unit 1

**Files:**
- Modify: `visualization_app/backend/api.py`
- Test: `tests/test_api_smoke.py`

**Approach:**
- Build `celltype_options` from the same normalized app-level series used for plot filtering, or share the normalization helper.
- Deduplicate after normalization so `Natural killer cell` and `CD8 T cell` collapse into one `CD8 T cell` option.
- Keep response field names unchanged.

**Patterns to follow:**
- Existing `gene_context()` response contract in `visualization_app/backend/api.py`.

**Test scenarios:**
- Happy path: gene context returns `CD8 T cell` and does not return `Natural killer cell`.
- Edge case: source datasets without NK keep current options unchanged.
- Integration: selecting `CD8 T cell` includes both source CD8 and source NK cells in downstream plot filtering.

**Verification:**
- Existing frontend can keep using `celltype_options` without any markup or JS changes.

- [x] **Unit 3: Preserve global UMAP-only rendering contract**

**Goal:** Remove Subset UMAP work from the active scope and ensure tests protect against accidental coordinate substitution.

**Requirements:** R1, R5, R6

**Dependencies:** Units 1-2

**Files:**
- Modify: `tests/test_api_smoke.py`
- Modify: `tests/test_simple_render.py`
- Modify: `README.md`
- Modify: `TEST.md`

**Approach:**
- Add or adjust tests so celltype filtering still renders valid PNG/PDF using existing UMAP coordinates.
- Document that selected celltype views remain Global UMAP and that NK is normalized into CD8 for app display.
- Avoid introducing new env vars, cache dirs, or UMAP dependencies.

**Patterns to follow:**
- Existing smoke tests for `/api/gene/{gene}/plots/celltype.png`.
- Existing README data-contract and current-status sections.

**Test scenarios:**
- Happy path: `/api/gene/{gene}/plots/celltype.png?celltype=CD8 T cell` succeeds when source data contains both CD8 and NK.
- Edge case: source-only NK cells are still reachable through the normalized `CD8 T cell` filter.
- Regression: no new subset-layout cache files or API parameters are required for plot rendering.

**Verification:**
- Unit tests and frontend syntax check remain compatible with unchanged frontend files.

## System-Wide Impact

- **Interaction graph:** Only app-level celltype normalization changes. Existing image endpoints, frontend controls, and renderers remain in place.
- **Error propagation:** No new compute or async failure path is introduced.
- **State lifecycle risks:** No persistent UMAP cache is introduced; existing in-memory image cache remains unchanged.
- **API surface parity:** Route names and query parameters remain unchanged. Only the returned celltype labels/options change.
- **Unchanged invariants:** Global UMAP coordinates remain the only UMAP coordinates used by the app.

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| NK-to-CD8 merge may be biologically disputed | Keep the mapping explicit, documented, and limited to app display/filtering rather than altering the source h5ad. |
| Context options and plot filters diverge | Use one normalization helper or shared path for both options and gene plot frame construction. |
| Existing cached plot frames keep old labels after code changes | Existing process-level cache resets on service restart; tests should instantiate fresh app state. |

## Documentation / Operational Notes

- Update README and TEST to say the app uses Global UMAP only for current single-cell panels.
- Document the app-level label normalization: `Natural killer cell -> CD8 T cell`.
- No new dependency, precompute command, cache directory, or frontend work is required.

## Sources & References

- Superseded plan: `docs/plans/2026-04-24-001-feat-auto-subset-umap-plan.md`
- Dataset statistics: `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md`
- Project guidance: `AGENT.md`
- h5ad access: `visualization_app/backend/atlas_store.py`
- Backend routing: `visualization_app/backend/api.py`
- Single-cell rendering: `visualization_app/backend/single_cell_render.py`
