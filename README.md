# scMR Visualization MVP

MR-guided single-cell evidence viewer for the four-organ atlas. This project is scoped as an MVP for browsing MR result tables and linking each hit gene to a low-memory single-cell visualization view.

## Scope

- Landing page starts from MR result filtering, not from generic atlas exploration
- Result rows deep-link into a gene-centered single-cell evidence page
- Single-cell rendering is constrained to a low-memory streaming design
- Page copy is English in the product UI

## Current Progress

- Project requirement entry: `AGENT.md`
- Reference implementation basis: `cellxgene/`
- Main design document: `scMR_streaming_MVP_技术设计文档v3.md`
- README and TEST entry points are now aligned with the current MVP boundary

## Current Milestone

Current milestone: design-complete MVP definition before implementation.

Definition of this milestone:
- homepage dataset/method/significance flow is fixed
- result-table-to-gene-page routing is fixed
- result table output is fixed to include robustness figures for the current filtered gene set
- single-cell page layout and export behavior are fixed
- current temporary field mapping `celltype -> celltype_manual` is explicitly documented

## Data Assumptions

- MR results directory: `/home/charles/MR/MR_analysis/results`
- Only files whose names do not start with `filter` are exposed on the landing page
- Single-cell atlas object: `/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad`
- Current single-cell obs fields used by the MVP:
  - `organ`
  - `condition_group`
  - `celltype_manual`

## Product Rules Frozen In This Milestone

- Method filter includes 6 MR methods plus `ALL`
- Result table must expose current-filter robustness assets and downloads:
  - forest plots for all genes in the current filtered set
  - MR robustness validation figures where available
  - image download
  - Excel download
- The 6 concrete methods currently are:
  - `Inverse variance weighted`
  - `MR Egger`
  - `Weighted median`
  - `Simple mode`
  - `Weighted mode`
  - `Wald ratio`
- Landing page filtering order is fixed:
  1. significance
  2. method
- Gene page single-cell `celltype` control is temporarily backed by `celltype_manual`
- `(Mixed) Pan-cancer` defaults to `organ = ALL`
- If the MR cancer type cannot be mapped to an existing single-cell organ, the page shows an English empty-state message instead of silently falling back to `ALL`

## Documents

- Requirements: `AGENT.md`
- Product and API design: `scMR_streaming_MVP_技术设计文档v3.md`
- Low-memory reference project: `cellxgene/README.md`
- Reproducible checks: `TEST.md`

## Environment

- Default Python environment on the remote host: `conda activate spatial`

## Next Step

Implement the MVP in one major change at a time:
1. landing page query flow
2. MR result table
3. gene-centered single-cell page
4. export and dry-run validation
