# scMR Visualization MVP

MR-guided single-cell evidence viewer for the four-organ atlas. The current implementation is a runnable MVP for filtering MR result tables, generating current-filter forest/robustness figures, and opening a gene-centered single-cell evidence canvas.

## Current Status

- Implementation milestone: runnable MVP
- Service entrypoint: `visualization_app/run.py`
- Product UI: English
- Runtime backend: `FastAPI + pandas + h5py + PIL`
- Celltype display normalization: `Natural killer cell -> CD8 T cell`
- Current cancer routing rule: `(Mixed) Pan-cancer -> organ = ALL`
- Active frontend path: `visualization_app/static/*`
- Third-party reference path kept aside: `cellxgene/`
- Frontend milestone: navigation portal plus eQTL workspace
- About page milestone: project-information page aligned with the current portal UI
- Portal header milestone: full-width top navigation bar with left/right alignment and a bottom divider line
- Frontend animation layer: local `GSAP` vendor asset served from `visualization_app/static/vendor/*`
- Dataset catalog status chips now use compact `SC Data +` / `SC Data -` labels so the single-cell availability state fits inside eQTL dataset cards
- Current figure iteration: `eQTL & SC` result cards now keep volcano/forest/heatmap control labels and input fields aligned on one baseline, the volcano card title matches the exported `MR Volcano Plot`, and the heatmap now shows only the three sensitivity metrics with a shared right-side `p<0.05 + 1/0.05` legend
- Current gene-page iteration: `eQTL & SC` gene evidence now includes a literature lookup card between Context Filters and Figure Panel, using `Neuroendocrine AND {gene}` against Europe PMC first, Crossref second, and a PubMed manual-search fallback; automatic matches require the selected gene plus NEN/neuroendocrine wording in the title or abstract
- Current AI export iteration: the `eQTL & SC`, `Gene browse`, and `Bidirectional MR` Markdown exports now start with direct downstream LLM instructions that forbid asking the user what to do and require immediate English report generation; Bidirectional MR now uses a compact export with only OR > 1 risk-direction top five and OR < 1 protective-direction top five records, adds readable clinical feature labels with UKB/FinnGen source guidance, and directs users back to the database for other clinical features
- Current Help iteration: the Help walkthroughs now include updated screenshots for eQTL single-cell filters and Gene browse dataset re-selection, plus AI-ready Markdown export steps for `eQTL & SC`, `Gene browse`, and `Bidirectional MR`
- Current milestone: `Bidirectional MR` now ships as an active workspace instead of a placeholder and mirrors the `Search -> Results` flow used by `eQTL & SC`
- Bidirectional MR figure rendering now applies an `Rscript` timeout and falls back to the PIL renderer so one stalled forest/heatmap subprocess does not block the single-worker service
- The shared R renderer now writes a temporary `.R` file before execution instead of passing long scripts through `Rscript -e`, restoring the intended R-rendered bidirectional forest/heatmap figures on this environment
- Bidirectional MR now includes the new FinnGen R12 neuroendocrine endpoints crossed with UKB Neale traits from `/home/charles/MR/MR_analysis/results/finngen_ukb`
- Deployment milestone: the repo now includes a `systemd` service template plus install script for long-running Linux hosting and temporary public-IP exposure
- Performance milestone: atlas metadata now warms during startup, gene plot frames are cached per gene, the core single-cell PNG views use the lightweight local renderer instead of `Rscript`, and the gene workspace stages image loading so six large figures do not render at once

## MVP Scope

- Root route `/` now serves a navigation homepage for `NEN-MRdb`
- Homepage includes:
  - project title and description
  - `About me` project-introduction page entry via `/static/about.html`
  - `eQTL-MR Explorer` entry pointing to the existing MR workspace via `/static/eqtl.html`
  - placeholder `Bidirectional Trait Mendelian Randomization` entry via `/static/trait-mr.html`
- Existing MR workspace is served separately at `/eqtl`
- Bidirectional MR workspace is served at `/trait-mr`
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
- Bidirectional Trait MR workspace now includes:
  - dataset-family catalog backed by `/home/charles/MR/MR_analysis/results/双病` plus `/home/charles/MR/MR_analysis/results/finngen_ukb`
  - explicit `10^-6` / `10^-8` instrument threshold selector
  - Search/Results-only workflow without the single-cell gene stage
  - result table keyed by `direction`, `outcome`, and MR robustness metrics
  - volcano / forest / sensitivity figures plus CSV / Excel export for the active bidirectional dataset
- Gene route exposes:
  - feature plot
  - density/organ/celltype evidence plots
  - 2x2 PNG canvas export
  - PDF export

## Data Contracts

- MR results root: `/home/charles/MR/MR_analysis/results`
- Bidirectional Trait MR results root: `/home/charles/MR/MR_analysis/results/双病`
- Additional Bidirectional Trait MR results root: `/home/charles/MR/MR_analysis/results/finngen_ukb`
- Atlas h5ad: `/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad`
- Current obs fields used by MVP:
  - `organ`
  - `status` or `condition_group`
  - `cell_type` or `celltype_manual`
- App-facing celltype labels merge `Natural killer cell` into `CD8 T cell`; the source h5ad is not modified.

## Reproducible Startup

```bash
conda activate spatial
cd /home/charles/MR/visualization
export SCMR_RESULTS_ROOT=/home/charles/MR/MR_analysis/results
export SCMR_TRAIT_RESULTS_ROOT=/home/charles/MR/MR_analysis/results/双病
export SCMR_H5AD_PATH=/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
export SCMR_FONT_THEME=times
python3 visualization_app/run.py --host 127.0.0.1 --port 18080
```

## Persistent Linux Deployment

Use the repo-managed `systemd` assets when the app needs to stay online after logout or reboot.

Files:
- `deploy/systemd/scmr-visualization.service`
- `deploy/systemd/scmr-visualization.env`
- `scripts/install_systemd_service.sh`

Install on the target Linux server:

```bash
cd /home/charles/MR/visualization
bash scripts/install_systemd_service.sh
```

The installed service:
- runs as `charles`
- uses `conda run -n spatial`
- binds to `0.0.0.0:18080`
- restarts automatically on failure or reboot
- reads runtime paths from `/etc/default/scmr-visualization`

Useful operations:

```bash
sudo systemctl status scmr-visualization.service
sudo systemctl restart scmr-visualization.service
sudo journalctl -u scmr-visualization.service -f
curl -fsS http://127.0.0.1:18080/health
```

Temporary public access for colleague testing:
- open TCP `18080` on the server firewall or cloud security group
- visit `http://<server-public-ip>:18080/`
- the main user-facing routes are `/`, `/eqtl`, and `/trait-mr`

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
- the Bidirectional MR page now uses the same search/results workspace logic as `/eqtl`, but keeps only the two relevant rail steps because the bidirectional datasets do not link into the single-cell gene canvas
- MR result rows are paginated client-side
- active frontend ownership has been moved out of the third-party `cellxgene/static/*` tree
- the active UI now uses a dynamic editorial/analysis-desk layout instead of a plain dashboard
- mouse-responsive background motion and live query/gene summaries are part of the current frontend layer
- startup curtain, image skeleton loaders, and GSAP-powered view transitions are part of the current UX
- the gene workspace now loads the six single-cell panels in sequence instead of firing all image renders in parallel, which reduces browser and server spikes on 20 万细胞 views
- the gene workspace now adds a literature lookup card for the selected gene, with Europe PMC / Crossref records when title or abstract mentions both the selected gene and NEN/neuroendocrine wording, plus a PubMed manual-search link when server-side lookup cannot complete
- the portal pages and exported MR plots now share one Times-style serif font theme for a more consistent English database presentation without changing font sizes
- the About page uses the shared editorial card system so it stays visually consistent with the existing homepage
- the portal module-card hover state now preserves readable text contrast for the `eQTL-MR` and `Bidirectional MR` entries
- the eQTL dataset catalog now keeps the active MR dataset card visibly highlighted with a dataset-tinted selected state synchronized to the left-side query control
- the result figure row now keeps the forest and heatmap cards visually aligned with the volcano card instead of rendering them at a smaller card height
- the volcano, forest, and heatmap figure-control labels and gene-input fields now share one aligned baseline across the result row
- the forest plot now uses a red/gray point legend for `FDR < 0.05` vs `FDR >= 0.05` and a separate non-red row tint for `OR <= 1` vs `OR > 1`
- the volcano card heading now reads `MR Volcano Plot` so the panel title matches the exported figure title
- the forest plot title is now `MR Forest Plot` with larger, unified UI typography and no subtitle line
- the heatmap figure is now titled `MR Sensitivity Analysis`, removes the subtitle line, keeps only `Heterogeneity`, `MR Egger`, and `MR-PRESSO`, uses a dedicated highlight color for `p < 0.05`, maps `0.05-1` onto one shared red-to-blue continuous scale, and places `p<0.05`, `1`, and `0.05` labels to the right of the legend bar
- the active font theme is centralized and now defaults to Times-style typography for both the frontend and exported plots
- the Bidirectional MR dataset catalog groups paired `-6` / `-8` files into one dataset family and lets the user switch instrument threshold from the left query builder without leaving the workspace
- the Bidirectional MR catalog also groups paired `1e-06` / `1e-08` FinnGen+UKB files into one card per organ-matched cancer type, using the same organ color language as the eQTL catalog
- the single-cell Organ, Status, and Celltype UMAP views now use `ggsci::scale_color_d3("category20", na.value = "grey80")` for categorical colors
- the Help page now explains the `Export AI report (.md)` action in all three workflows so users can download the prepared Markdown context and send it directly to an LLM for interpretation and analysis


# how to start
- local foreground start: `bash /home/charles/MR/visualization/scripts/start_mvp_server.sh`
- local default URL: `http://127.0.0.1:18080`
- persistent Linux service: `bash /home/charles/MR/visualization/scripts/install_systemd_service.sh`
