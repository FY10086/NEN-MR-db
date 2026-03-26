# scMR Visualization MVP

MR-guided single-cell evidence viewer for the four-organ atlas. The current implementation is a runnable MVP for filtering MR result tables, generating current-filter forest/robustness figures, and opening a gene-centered single-cell evidence canvas.

## Current Status

- Implementation milestone: runnable MVP
- Service entrypoint: `visualization_app/run.py`
- Product UI: English
- Runtime backend: `FastAPI + pandas + h5py + PIL`
- Current temporary mapping: `celltype -> celltype_manual`
- Current cancer routing rule: `(Mixed) Pan-cancer -> organ = ALL`
- Active frontend path: `visualization_app/static/*`
- Third-party reference path kept aside: `cellxgene/`
- Frontend milestone: dynamic editorial-style single-page workspace
- Frontend animation layer: local `GSAP` vendor asset served from `visualization_app/static/vendor/*`

## MVP Scope

- Landing page starts from MR result filtering
- Result table exposes at least:
  - `gene`
  - `method`
  - `beta`
  - `se`
  - `pval`
  - `fdr`
  - `nsnp`
  - `outcome`
- Current filtered gene set exposes:
  - forest overview PNG
  - MR robustness PNG
  - Excel download
- Result table is now paginated in the active UI
- Gene route exposes:
  - feature plot
  - density/organ/celltype evidence plots
  - 2x2 PNG canvas export
  - PDF export

## Data Contracts

- MR results root: `/home/charles/MR/MR_analysis/results`
- Atlas h5ad: `/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad`
- Current obs fields used by MVP:
  - `organ`
  - `condition_group`
  - `celltype_manual`

## Reproducible Startup

```bash
conda activate spatial
cd /home/charles/MR/visualization
export SCMR_RESULTS_ROOT=/home/charles/MR/MR_analysis/results
export SCMR_H5AD_PATH=/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
python3 visualization_app/run.py --host 127.0.0.1 --port 18080
```

## Verified Example

- Dataset: `eQTL_GCST90477252_Mix_cancer.csv`
- Display name: `GWAScatalog-Pan-cancer`
- Significance filter: `fdr < 0.05`
- Default organ: `ALL`
- Verified gene example: `CLEC4F`

## Documents

- Requirements/design entry: `AGENT.md`
- Product/API design: `scMR_streaming_MVP_技术设计文档v3.md`
- Verification commands: `TEST.md`

## Current UX Direction

- search setup, MR results, and gene evidence are split into separate views
- MR result rows are paginated client-side
- active frontend ownership has been moved out of the third-party `cellxgene/static/*` tree
- the active UI now uses a dynamic editorial/analysis-desk layout instead of a plain dashboard
- mouse-responsive background motion and live query/gene summaries are part of the current frontend layer
- startup curtain, image skeleton loaders, and GSAP-powered view transitions are part of the current UX


#how to start
-  bash /home/charles/MR/visualization/scripts/start_mvp_server.sh
-  http://127.0.0.1:18080
