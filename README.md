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
- Frontend milestone: navigation portal plus eQTL workspace
- About page milestone: project-information page aligned with the current portal UI
- Portal header milestone: full-width top navigation bar with left/right alignment and a bottom divider line
- Frontend animation layer: local `GSAP` vendor asset served from `visualization_app/static/vendor/*`
- Current figure iteration: `eQTL & SC` result cards now keep volcano/forest/heatmap at the same on-page card scale, the forest plot uses red/gray `FDR` points with separate `OR` row tints, and the heatmap has been restyled as `MR Sensitivity Analysis` with a darker gray caution legend

## MVP Scope

- Root route `/` now serves a navigation homepage for `NEN-MRdb`
- Homepage includes:
  - project title and description
  - `About me` project-introduction page entry via `/static/about.html`
  - `eQTL-MR Explorer` entry pointing to the existing MR workspace via `/static/eqtl.html`
  - placeholder `Bidirectional Trait Mendelian Randomization` entry via `/static/trait-mr.html`
- Existing MR workspace is served separately at `/eqtl`
- About page now includes:
  - `Statistics` board with MR and single-cell atlas summary tiles
  - `Contact Us` section with four contacts
  - placeholder `News and Update` panel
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

- a dedicated portal homepage is now separated from the existing eQTL workflow page
- the homepage/about/trait pages now share a GPSAdb-style full-width top navigation bar with the brand on the far left, menu on the far right, and a divider line below
- the About page now mirrors the portal language instead of using an empty placeholder
- search setup, MR results, and gene evidence remain split into separate views inside the eQTL workspace
- MR result rows are paginated client-side
- active frontend ownership has been moved out of the third-party `cellxgene/static/*` tree
- the active UI now uses a dynamic editorial/analysis-desk layout instead of a plain dashboard
- mouse-responsive background motion and live query/gene summaries are part of the current frontend layer
- startup curtain, image skeleton loaders, and GSAP-powered view transitions are part of the current UX
- the portal pages and exported MR plots now share one sans-serif font theme for a more consistent English database presentation without changing font sizes
- the About page uses the shared editorial card system so it stays visually consistent with the existing homepage
- the portal module-card hover state now preserves readable text contrast for the `eQTL-MR` and `Bidirectional MR` entries
- the eQTL dataset catalog now keeps the active MR dataset card visibly highlighted with a dataset-tinted selected state synchronized to the left-side query control
- the result figure row now keeps the forest and heatmap cards visually aligned with the volcano card instead of rendering them at a smaller card height
- the forest plot now uses a red/gray point legend for `FDR < 0.05` vs `FDR >= 0.05` and a separate non-red row tint for `OR <= 1` vs `OR > 1`
- the forest plot title is now `MR Forest Plot` with larger, unified UI typography and no subtitle line
- the heatmap figure is now titled `MR Sensitivity Analysis`, removes the subtitle line, uses larger unified UI labels, applies a darker gray-threshold plus five-metric color scheme, and includes a compact upper-right `Interpretive Caution` legend for the gray tiles
- the active font theme is centralized so the frontend and exported plots can be switched back to Times-style typography from one configuration point per layer if needed


#how to start
-  bash /home/charles/MR/visualization/scripts/start_mvp_server.sh
-  http://127.0.0.1:8080
