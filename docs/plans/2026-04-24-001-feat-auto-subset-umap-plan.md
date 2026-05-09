---
title: "feat: Add automatic Subset UMAP layout mode"
type: feat
status: superseded
date: 2026-04-24
superseded_by: docs/plans/2026-04-24-002-refactor-global-umap-celltype-normalization-plan.md
---

# feat: Add automatic Subset UMAP layout mode

> Superseded on 2026-04-24. Current decision: do not recompute dimensionality reduction for selected celltype subsets. Keep Global UMAP and normalize the NK label into CD8 instead. See `docs/plans/2026-04-24-002-refactor-global-umap-celltype-normalization-plan.md`.

## Overview

Add an automatic layout mode for the gene-level single-cell evidence page. The default user behavior stays simple: users select organ, status, and celltype filters as they do today; the backend decides whether the celltype view should use the existing global atlas UMAP or a recomputed subset UMAP.

The primary rule is:

- If the active filtered cell count is less than 40,000, render the celltype panel using a cached Subset UMAP layout.
- If the active filtered cell count is 40,000 or more, render the celltype panel using the existing Global UMAP layout.

This keeps small cell populations from looking artificially scattered in global coordinates while avoiding expensive recomputation for large selections.

The frontend remains display-only for this iteration. Existing image tags and download links continue to request the same plot URLs; the backend returns the best available rendered image.

## Problem Frame

The current celltype panel filters cells and renders the original `X_umap` coordinates. That is correct for answering where selected cells live in the full atlas, but it becomes visually weak when the selected population is small or combines sparse cell types: the remaining points inherit global atlas geometry and can look fragmented rather than revealing their internal structure.

The dataset statistics in `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md` show that the atlas has 171,430 cells and 12 `cell_type` labels. Many selected combinations are small enough to recompute cheaply, while many larger combinations should remain global. A fixed 40k cutoff is a pragmatic MVP boundary that aligns with the project's first-principles / MVP-first guidance in `AGENT.md`.

## Requirements Trace

- R1. Preserve the current fast Global UMAP behavior for large selections and for all non-celltype plots.
- R2. Automatically use Subset UMAP for filtered cell selections below 40,000 cells without requiring a separate user decision.
- R3. Cache computed subset coordinates persistently so repeated selections avoid recomputation across requests and service restarts.
- R4. Keep labels unchanged: Subset UMAP changes coordinates only; it does not recluster or relabel cells.
- R5. Use existing h5ad embeddings as the source space when possible, preferring `X_harmony` then `X_pca`, instead of recomputing PCA from raw expression for the MVP.
- R6. Keep the frontend layout unchanged; existing celltype plot URLs should render either Subset UMAP or Global UMAP transparently.
- R7. Keep implementation bounded to the gene-level single-cell evidence path and update README / TEST documentation.

## Scope Boundaries

- Do not introduce a general cellxgene-style interactive point canvas in this iteration.
- Do not recluster subsets or create new biological annotations.
- Do not recompute PCA from raw expression unless both `X_harmony` and `X_pca` are unavailable.
- Do not precompute all 4,095 possible celltype combinations in the first implementation.
- Do not change MR table filtering, MR plot rendering, or bidirectional MR behavior.
- Do not add frontend badges, helper text, polling UI, or layout changes in this iteration.

### Deferred to Separate Tasks

- Optional full precompute job for all layouts under the threshold: future operational task after runtime measurements.
- Downsampled preview for large subsets: future UX enhancement if users need manual override for large selections.
- Browser-rendered scatter coordinates: future frontend architecture change; this plan keeps backend-rendered PNG/PDF panels.
- User-visible explanation of Global versus Subset mode: future UX enhancement if users ask for interpretability controls.

## Context & Research

### Relevant Code and Patterns

- `visualization_app/backend/api.py` owns FastAPI routes, gene plot filtering, in-memory PNG/PDF cache keys, and startup warmup.
- `visualization_app/backend/atlas_store.py` owns direct h5py-backed access to `obs`, `X`, gene expression, and `obsm/X_umap`.
- `visualization_app/backend/single_cell_render.py` renders categorical, feature, density, and status-comparison single-cell figures from DataFrames containing `umap_1` and `umap_2`.
- `visualization_app/static/js/app.js` builds gene plot URLs, applies gene filters, stages image loading with concurrency 2, and sets download links; this should remain unchanged unless implementation discovers a URL-compatibility issue.
- `visualization_app/static/eqtl.html` contains the gene filter controls and the Celltype View card; this plan intentionally avoids layout changes.
- `tests/test_api_smoke.py` and `tests/test_atlas_store_contract.py` create small h5ad fixtures and assert current gene context and plot contracts.
- `tests/test_frontend_contract.py` checks expected frontend element IDs.

### Institutional Learnings

- `AGENT.md` emphasizes low-memory, near-immediate response for about 200k cells, MVP-first development, and one major change per iteration.
- `docs/ideation/2026-04-13-umap-celldimplot-refinement.md` already improved the global categorical rendering path through visual hierarchy, point ordering, and purity-aware styling. This plan builds on that rather than replacing it.
- `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md` establishes the 171,430-cell dataset shape, 12 `cell_type` labels, and combination-size distribution.

### External References

- External research is intentionally skipped for this planning pass. The implementation should follow local h5py/FastAPI patterns and the existing h5ad embeddings already present in this dataset.

## Key Technical Decisions

- Backend owns the mode decision: This avoids duplicating thresholds in JS and keeps exported PNG/PDF behavior consistent with the displayed image.
- The 40k threshold is configurable: Use an environment variable such as `SCMR_SUBSET_UMAP_CELL_THRESHOLD`, defaulting to `40000`, so production tuning does not require code changes.
- Subset layout cache stores coordinates, not images: Coordinate cache is reusable across genes and render formats; image cache remains the existing short-lived in-memory cache.
- Cache keys include dataset identity and filter identity: The layout cache must invalidate when the h5ad path, h5ad mtime, embedding basis, selected organs, selected status, selected celltypes, or UMAP parameters change.
- Use `X_harmony` before `X_pca`: The current dataset includes both; `X_harmony` is likely a better integrated latent space for multi-dataset atlas subsets, while `X_pca` is the fallback.
- Fail closed to Global UMAP: If subset computation fails, times out, or required dependencies are missing, the celltype panel should still render with Global UMAP.
- Keep the existing frontend unchanged: No mode badge, helper text, or polling in the MVP. The returned image is the interface.

## Open Questions

### Resolved During Planning

- Should users manually choose Global versus Subset UMAP? Resolved: no. The backend should use autonomous interpretation with a 40k-cell cutoff.
- Should the page explain why Global or Subset was chosen? Resolved: no for this iteration. The frontend only displays the rendered image.
- Should Subset UMAP recluster? Resolved: no. It should only recompute coordinates and retain existing labels.
- Should all combinations be precomputed? Resolved: no. The MVP should compute on demand and optionally warm small combinations later.

### Deferred to Implementation

- Exact UMAP dependency: Determine whether `umap-learn` is available in the deployment environment; if missing, add it to environment documentation or implement a controlled dependency check.
- Exact runtime timeout: Start with a conservative default and tune after measuring real subset computations in the `spatial` environment.
- Exact cache serialization format: Prefer Parquet when available; otherwise use compressed NumPy or CSV to avoid adding a heavy dependency just for caching.

## High-Level Technical Design

> *This illustrates the intended approach and is directional guidance for review, not implementation specification. The implementing agent should treat it as context, not code to reproduce.*

```mermaid
flowchart TD
    A[Gene plot request: celltype.png/pdf] --> B[Build gene plot frame]
    B --> C[Apply organ/status/celltype filters]
    C --> D{Filtered cells < 40,000?}
    D -- No --> G[Render Global UMAP with existing coordinates]
    D -- Yes --> E{Subset layout cached?}
    E -- Ready --> F[Swap in cached subset coordinates]
    E -- Missing --> H[Compute subset layout within backend request policy]
    H --> I{Layout ready?}
    I -- Yes --> F
    I -- No --> J[Render Global UMAP fallback]
    F --> K[Render celltype panel]
    G --> K
    J --> K
```

The first implementation should prioritize deterministic image responses over exposing job state. If a small subset is not cached yet, the backend may compute synchronously up to a configured timeout. If the layout is not ready in time, the same image endpoint returns Global UMAP and logs the fallback.

## Implementation Units

- [ ] **Unit 1: Add atlas embedding and identity accessors**

**Goal:** Extend h5ad access so the backend can compute subset layouts from `obsm/X_harmony` or `obsm/X_pca` and persist cache entries with stable cell identifiers.

**Requirements:** R3, R5

**Dependencies:** None

**Files:**
- Modify: `visualization_app/backend/atlas_store.py`
- Test: `tests/test_atlas_store_contract.py`
- Test: `tests/test_api_smoke.py`

**Approach:**
- Add read-only accessors for available `obsm` keys and selected embedding matrices.
- Prefer `X_harmony`, then `X_pca`, while keeping `X_umap` behavior unchanged.
- Expose stable cell identifiers from `obs/_index` or fallback positional indices for cache serialization.
- Keep memory posture explicit: load only the chosen embedding when needed and mark arrays read-only after loading.

**Patterns to follow:**
- Existing `get_obs_frame()`, `get_umap_coords()`, and `_decode_categorical_group()` patterns in `visualization_app/backend/atlas_store.py`.

**Test scenarios:**
- Happy path: fixture h5ad with `X_harmony`, `X_pca`, and `X_umap` returns `X_harmony` as the preferred subset basis.
- Edge case: fixture h5ad without `X_harmony` returns `X_pca` as the fallback basis.
- Error path: fixture h5ad without either subset basis reports a controlled unavailable state rather than crashing a plot request.
- Integration: existing gene context and plot tests still pass with fixtures that only include `X_umap`.

**Verification:**
- Existing atlas contract behavior remains unchanged.
- New tests prove basis selection and fallback behavior.

- [ ] **Unit 2: Introduce persistent Subset UMAP layout cache**

**Goal:** Add a backend service module that normalizes subset keys and stores computed coordinates on disk for reuse across genes, formats, requests, and service restarts.

**Requirements:** R2, R3, R4, R6

**Dependencies:** Unit 1

**Files:**
- Create: `visualization_app/backend/subset_umap_cache.py`
- Modify: `visualization_app/backend/api.py`
- Test: `tests/test_subset_umap_cache.py`
- Test: `tests/test_api_smoke.py`

**Approach:**
- Create a cache root controlled by `SCMR_SUBSET_UMAP_CACHE_DIR`, defaulting to a repo-local or temp-safe cache directory documented for deployment.
- Normalize filter keys by sorting organ values and celltype values; include status, h5ad path identity, h5ad mtime, basis name, threshold, and UMAP parameters.
- Persist `meta.json` plus coordinate payload. Use a compact format available in the environment; do not make Parquet mandatory unless the dependency already exists.
- Guard cache writes with locks so concurrent same-key requests do not corrupt partial outputs.
- Treat cache writes as atomic: write to a temporary path and rename only when metadata and coordinates are complete.

**Patterns to follow:**
- Existing in-memory LRU cache style in `visualization_app/backend/api.py`.
- Existing environment-variable configuration style for `SCMR_GENE_PLOT_CACHE_LIMIT` and `SCMR_R_RENDER_TIMEOUT_SECONDS`.

**Test scenarios:**
- Happy path: identical filter inputs in different orders produce the same subset key.
- Happy path: a ready cache entry is returned without scheduling a new job.
- Edge case: h5ad mtime or basis name changes produce a different cache key.
- Edge case: empty or all-celltype filters at or above threshold do not create a subset cache entry.
- Error path: a corrupt cache entry is treated as missing without crashing the API.
- Integration: concurrent same-key requests cannot read a partially written coordinate file.

**Verification:**
- Coordinate cache survives across object re-instantiation in tests.
- Cache keys and payloads are deterministic and serializable.

- [ ] **Unit 3: Add subset layout computation**

**Goal:** Compute two-dimensional UMAP coordinates for selected cells below the threshold using the chosen latent basis, without reclustering or changing labels.

**Requirements:** R2, R4, R5

**Dependencies:** Unit 1, Unit 2

**Files:**
- Create: `visualization_app/backend/subset_umap_compute.py`
- Modify: `visualization_app/backend/subset_umap_cache.py`
- Test: `tests/test_subset_umap_compute.py`

**Approach:**
- Select rows from the preferred latent basis using the same mask as the celltype plot.
- Run neighbors and UMAP from the latent basis with fixed parameters and fixed random seed.
- Use a deterministic fallback for tiny subsets where UMAP is not meaningful.
- Store only cell index, optional cell id, and `umap_1` / `umap_2` coordinates.
- Do not include gene expression in the layout cache; layouts are reusable across genes.
- Add an implementation-time dependency check that returns `unavailable` with a clear reason if the UMAP dependency is missing.
- Apply a request-time timeout or budget so an uncached subset cannot stall the plot endpoint indefinitely.

**Patterns to follow:**
- The project already uses Python-native lightweight rendering for performance-sensitive single-cell paths in `visualization_app/backend/single_cell_render.py`.

**Test scenarios:**
- Happy path: a synthetic embedding subset below 40k produces one coordinate pair per selected cell.
- Happy path: repeated computation with the same input and seed returns stable coordinates within tolerance.
- Edge case: one-cell and two-cell subsets return deterministic coordinates without invoking invalid UMAP settings.
- Edge case: missing basis returns unavailable and leaves Global UMAP available.
- Error path: computation exception returns a controlled failure result so callers can render Global UMAP.

**Verification:**
- Tests cover the computation independently from FastAPI routing.
- No test requires the full production h5ad.

- [ ] **Unit 4: Wire automatic layout mode into the existing celltype plot endpoint**

**Goal:** Make the existing celltype plot endpoint select Global or Subset UMAP automatically without changing the frontend URL contract.

**Requirements:** R1, R2, R4, R6

**Dependencies:** Unit 1, Unit 2, Unit 3

**Files:**
- Modify: `visualization_app/backend/api.py`
- Modify: `visualization_app/backend/single_cell_render.py`
- Test: `tests/test_api_smoke.py`
- Test: `tests/test_simple_render.py`

**Approach:**
- Apply the existing organ/status/celltype mask first, then count selected cells.
- For `plot_name == "celltype"` only, request a subset layout decision when the selected count is below threshold.
- When a ready subset layout exists, replace `umap_1` and `umap_2` in the scoped render frame before calling the existing categorical renderer.
- When a subset layout is missing, compute it synchronously within the configured backend budget; if unavailable or timed out, render with global coordinates.
- Extend image cache keys with resolved layout mode and subset cache key so global and subset images never collide.
- Preserve feature, density, organ, status, and status comparison plot behavior.
- Do not add a new frontend-facing metadata endpoint unless implementation needs it for testing or debugging.

**Patterns to follow:**
- `_render_gene_plot_cached()` and `_gene_plot_cache_key()` in `visualization_app/backend/api.py`.
- Existing categorical renderer contract in `visualization_app/backend/single_cell_render.py`.

**Test scenarios:**
- Happy path: a celltype request below threshold with ready subset coordinates renders a valid PNG using substituted coordinates.
- Happy path: a celltype request at exactly 40,000 or above threshold renders Global UMAP.
- Edge case: no celltype selected but organ/status filters reduce the subset below threshold; backend still applies the same automatic rule.
- Edge case: selected subset has zero cells; renderer returns the existing empty-state figure.
- Error path: subset computation failure falls back to Global UMAP and does not break PNG/PDF response.
- Integration: image cache distinguishes global and subset renderings for the same gene/filter request.

**Verification:**
- Existing plot endpoints remain backward compatible.
- The same frontend image URL path returns a valid image regardless of whether the backend chose global or subset mode.

- [ ] **Unit 5: Document configuration and validation workflow**

**Goal:** Update project docs so deployment and testing reflect the new layout mode, cache directory, threshold, and fallback behavior.

**Requirements:** R7

**Dependencies:** Units 1-4

**Files:**
- Modify: `README.md`
- Modify: `TEST.md`
- Modify: `deploy/systemd/scmr-visualization.env`
- Modify: `scripts/start_mvp_server.sh`

**Approach:**
- Document the automatic 40k rule and clarify that Global UMAP remains the fallback for large selections or failed subset jobs.
- Add environment variables for threshold, cache directory, and optional subset timeout.
- Add manual smoke checks for a small selection expected to choose Subset UMAP and a large selection expected to choose Global UMAP.
- Document that the frontend layout is intentionally unchanged and the backend decides the layout transparently.
- Keep docs in English for user-facing project descriptions, consistent with `AGENT.md`.

**Patterns to follow:**
- Existing README current-status and data-contract sections.
- Existing TEST smoke-test style.

**Test scenarios:**
- Test expectation: none for docs-only text, but the implementation should update existing automated tests in earlier units.

**Verification:**
- README and TEST describe the same threshold and cache behavior as the backend defaults.
- Deployment env examples include safe defaults.

## System-Wide Impact

- **Interaction graph:** Gene filter changes still trigger the same image refresh path; only the backend implementation of the celltype plot changes.
- **Error propagation:** Subset layout failures should not turn image endpoints into 500 responses when Global UMAP can render.
- **State lifecycle risks:** The new persistent cache introduces stale-entry and partial-write risks; cache keys must include dataset identity, and writes must be atomic.
- **API surface parity:** PNG and PDF endpoints must resolve the same layout decision for identical filters. Canvas export should either use the same decision for the Celltype View tile or explicitly stay Global UMAP until follow-up work.
- **Integration coverage:** Tests must cover routing through API, cache state, and render frame coordinate substitution, not only isolated compute helpers.
- **Unchanged invariants:** Existing MR query APIs, non-celltype single-cell plots, and gene context response basics stay compatible.

## Risks & Dependencies

| Risk | Mitigation |
|------|------------|
| UMAP dependency missing in the deployment environment | Add a controlled dependency check and fallback to Global UMAP with `layout_status=unavailable`; document installation if needed. |
| First request for a small subset blocks too long | Enforce a backend compute budget; if the subset is not ready in time, render Global UMAP and rely on the persistent cache for later requests once implemented or precomputed. |
| Cache grows without bound | Use one cache root and metadata that allows later pruning; defer automated eviction until real disk growth is measured. |
| Subset UMAP changes biological interpretation | Retain existing labels and document that small filtered celltype views may use subset coordinates automatically. |
| Different workers duplicate compute | MVP can prevent cache corruption with atomic writes; persistent ready-cache avoids repeated work after the first completion. Cross-process locking can be added if duplication becomes costly. |
| Global and subset images collide in memory cache | Include layout mode and subset cache key in image cache keys. |

## Documentation / Operational Notes

- Add default env values to `scripts/start_mvp_server.sh` and `deploy/systemd/scmr-visualization.env`.
- The cache directory should be outside static assets and should not be served directly.
- Consider a later maintenance command to precompute the 63 small layouts identified in `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md`.
- Logs should include subset key, selected cell count, basis, mode decision, compute duration, and fallback reason.

## Sources & References

- Planning context: `docs/ideation/2026-04-24-subset-umap-dataset-statistics.md`
- Related ideation: `docs/ideation/2026-04-13-umap-celldimplot-refinement.md`
- Project guidance: `AGENT.md`
- Backend routing: `visualization_app/backend/api.py`
- h5ad access: `visualization_app/backend/atlas_store.py`
- Single-cell rendering: `visualization_app/backend/single_cell_render.py`
- Frontend gene workspace: `visualization_app/static/js/app.js`
- Frontend markup: `visualization_app/static/eqtl.html`
