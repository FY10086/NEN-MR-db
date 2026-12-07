# NENIA Project Composition, Current Progress, and Figure 1A Workflow Drawing Notes

Updated: 2026-06-29

Atlas note (2026-12-07): the website and download catalog now use the 76-sample atlas, 206,434 final cells from 281,989 input cells, across 8 datasets and 4 organs. Sections below that still cite 171,430 cells or 88 samples describe the earlier atlas.
Project server path: `/data/NEN-MR`
Website project path: `<repo-root>`
Current online service: `http://127.0.0.1:18080/` (access from inside the server)

---

## 1. One-sentence summary

NENIA is a database that integrates Mendelian randomization (MR) results for neuroendocrine neoplasms (NENs) and links them to single-cell evidence. The project brings together NEN-related GWAS/FinnGen outcomes, eQTL exposures, bidirectional phenotype MR results, and a four-organ NEN/normal single-cell atlas in one interactive website. A user can move from candidate gene or phenotype causal evidence to expression evidence by organ, tumor status, and cell type, and can export a machine-readable Markdown report for downstream LLM-assisted interpretation.

The core purpose is a continuous evidence chain from data sources, MR analysis, and sensitivity tests through single-cell expression, visualization, and report export.

---

## 2. Overall project composition

The project root `/data/NEN-MR` is organized into four main parts:

| Module | Path | Role | Current status |
|---|---|---|---|
| Raw data and specification layer | `/data/NEN-MR/MR-raw` | Records data sources, NEN outcome definitions, data licenses, manifests, pipeline specifications, and the FinnGen ingestion runbook | Complete specification documents and configuration baseline are in place |
| MR results layer | `/data/NEN-MR/MR_analysis` | Stores eQTL-MR, bidirectional trait MR, FinnGen+UKB MR, and release download packages | Result tables and release packages that the website can read are in place |
| Single-cell atlas layer | `/data/NEN-MR/MR-scdata` | Stores the four-organ NEN/normal single-cell atlas, Seurat/H5AD objects, and QC and annotation history | The final atlas is complete and connected to the website |
| Website and interactive display layer | `<repo-root>` | FastAPI backend, static frontend, figure rendering, download endpoints, help pages, and AI report export | A runnable v1/MVP database website is in place |

---

## 3. Raw data and standardization design layer: `MR-raw`

`MR-raw` is the specification and data-ingestion design layer. Its purpose is to make every later MR result traceable to the original source, phenotype definition, parameter version, and data license.

### 3.1 Key documents

Path: `/data/NEN-MR/MR-raw/docs`

Important documents include:

- `00_scope.md`: Defines project scope. The goal is an integrated NEN MR-results database with a unified outcome registry, exposure panels, reproducible MR analysis, sensitivity analysis, multiple testing, evidence grading, and provenance.
- `01_data_sources_and_licenses.md`: Defines the data-source license matrix, separating data that may be publicly redistributed, data that may be downloaded but not redistributed, and controlled-access data.
- `02_outcome_definition_NET.md`: Defines the NEN outcome registry and states that different control definitions, histologies, and sources must not be forcibly merged.
- `04_methods_and_parameters.md`: Fixes MR methods parameters, including IVW as the primary analysis, weighted median as the robust analysis, MR-Egger as a diagnostic, instrument thresholds of 5e-8 and 1e-6, clumping, harmonization, palindromic SNP handling, and Steiger filtering.
- `12_merge_strategy.md`: Defines the multi-source integration strategy. The canonical registry takes priority, source-specific ingest does not drop information, and versions coexist rather than overwrite one another.
- `13_finngen_ingestion_runbook.md`: Defines the ingestion workflow that uses FinnGen R12/DF12 as the starting source.

### 3.2 Configuration and pipelines

Paths: `/data/NEN-MR/MR-raw/configs` and `/data/NEN-MR/MR-raw/pipelines`

Existing configuration categories:

- `configs/phenotypes/net_outcomes.yaml`: NEN-related outcome definitions.
- `configs/sources/*.yaml`: Data-source configuration for FinnGen, GWAS Catalog, OpenGWAS, GTEx, UKB, and related sources.
- `configs/analysis/*.yaml`: Default MR parameters, multiple testing, sensitivity analysis, colocalization, and Tier rules.
- `configs/merge/*.yaml`: Canonical traits and source-mapping strategy.

Pipeline documents run from `00_bootstrap` through `90_publish` and cover acquisition, standardization, instrument construction, harmonization, MR execution, sensitivity analysis, colocalization, postprocessing, and publication.

### 3.3 Elements that correspond to Figure 1A

Draw this on the far left of Figure 1A as the “Data source and registry layer”:

- FinnGen R12 / DF12 endpoints
- GWAS Catalog / OpenGWAS / UKB Neale / QTL resources
- NEN outcome registry
- Exposure and trait panels
- Manifest, license, and provenance records

---

## 4. MR results layer: `MR_analysis`

`MR_analysis` is the MR result source that the website currently reads directly.

### 4.1 eQTL-MR results

Path: `/data/NEN-MR/MR_analysis/results`

The current root directory contains 10 primary eQTL-MR result CSVs. Each file has about 59,000–62,000 rows. Fields include:

- `gene`
- `exposure`
- `outcome`
- `sample_exposure`
- `sample_outcome`
- `method`
- `nsnp`
- `beta`
- `se`
- `pval`
- `fdr`
- sensitivity-related columns

Number of eQTL-MR datasets connected to the website: 10.

They fall into two groups:

1. FinnGen NEN endpoints:
   - colorectal neuroendocrine
   - lung neuroendocrine
   - pancreas neuroendocrine
   - rectum neuroendocrine
   - small intestine neuroendocrine
   - stomach neuroendocrine

2. GWAS Catalog / pan-cancer / lung cancer datasets:
   - lung cancer
   - pan-cancer mixed cancer datasets
   - lung cancer African American dataset

`filter_*_fdr0.05.csv` files are also present as FDR-filtered significant-result tables.

### 4.2 Bidirectional trait MR results

Paths:

- `/data/NEN-MR/MR_analysis/results/双病`
- `/data/NEN-MR/MR_analysis/results/finngen_ukb`

Number of bidirectional MR dataset families currently connected to the website: 10.

Bidirectional MR results support two instrument thresholds:

- genome-wide threshold: `5e-8` / file suffix `-8` or `1e-08`
- exploratory threshold: `1e-6` / file suffix `-6` or `1e-06`

Result-table fields include:

- `exposure`
- `outcome`
- `sample_exposure`
- `sample_outcome`
- `direction`
- `method`
- `nsnp`
- `beta`
- `se`
- `pval`
- `fdr`
- heterogeneity / pleiotropy / MR-PRESSO-related fields

The current result scope includes:

- GWAS trait -> FinnGen NEN endpoint
- FinnGen NEN endpoint -> UKB Neale trait
- bidirectional direction information with NEN as exposure and NEN as outcome

### 4.3 Release download packages

Path: `/data/NEN-MR/MR_analysis/results/downloads`

Release packages currently available:

| File | Size | Purpose |
|---|---:|---|
| `NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip` | 40.88 MB | eQTL-MR release CSV package |
| `NEN-MRdb_v1_eqtl_mr_result_tables.xlsx` | 81.27 MB | eQTL-MR Excel workbook |
| `NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip` | 18.74 MB | Bidirectional trait MR release CSV package |
| `NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx` | 35.93 MB | Bidirectional trait MR Excel workbook |

The website Download page currently exposes CSV download options first in the public display. XLSX files are retained as equivalent release artifacts already present on the backend.

---

## 5. Single-cell atlas layer: `MR-scdata`

### 5.1 Final atlas objects

Final atlas paths:

- QS: `/data/NEN-MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.qs`
- H5AD: `/data/NEN-MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`

The website currently reads the H5AD:

`/data/NEN-MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`

The service health check reports:

- cells: 171,430
- status options: Normal / Tumor
- current status field: `status`

### 5.2 Final atlas composition

Overall scale:

- 171,430 cells
- 88 samples
- 45,004 genes
- 4 organs
- 2 statuses: Tumor / Normal
- 12 broad cell types

By organ:

| Organ | Cells | Samples | Normal cells | Tumor cells |
|---|---:|---:|---:|---:|
| Lung | 75,344 | 35 | 36,289 | 39,055 |
| Pancreas | 46,739 | 26 | 11,281 | 35,458 |
| Small intestine | 32,869 | 22 | 15,712 | 17,157 |
| Stomach | 16,478 | 5 | 10,919 | 5,559 |
| Total | 171,430 | 88 | 74,201 | 97,229 |

By broad cell type:

| Cell type | Cells |
|---|---:|
| Neuroendocrine cell | 43,759 |
| CD4 T cell | 32,625 |
| Macrophage | 22,247 |
| Luminal-like epithelial cell | 20,418 |
| Fibroblast | 14,615 |
| CD8 T cell | 11,659 |
| Endothelial cell | 9,452 |
| B cell | 6,689 |
| Plasma | 3,687 |
| Smooth muscle cell | 2,831 |
| Mast cell | 2,541 |
| Natural killer cell | 907 |

The website display layer merges `Natural killer cell` into the `CD8 T cell` related label. The source H5AD is left unchanged.

### 5.3 Role of the single-cell atlas on the website

The single-cell atlas is downstream context for MR evidence:

- A user enters gene-level single-cell evidence from a significant eQTL-MR gene.
- A user can also type a gene directly in Gene browse, summarize evidence across multiple MR datasets, and then inspect single-cell expression.
- Single-cell figures include feature plots, density plots, organ categorical plots, cell-type categorical plots, status comparisons, and violin, dot, and composition views.
- The gene expression summary produces tables aggregated by organ and cell type, with average expression, percent expressed, scaled average expression, n_cells, and n_samples. Those tables are included in the AI-readable Markdown report.

### 5.4 Single-cell release files

| Resource | Backend path | Public download filename | Size |
|---|---|---|---:|
| Final atlas QS | `reannov4_final/data/seu.qs` | `NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.qs` | 1.18 GB |
| Final atlas H5AD | `reannov4_final/data/seu.h5ad` | `NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.h5ad` | 0.99 GB |
| Pre-filtered QS | `reanno2/data/04_seurat_intermediate.qs` | `NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.qs` | 1.73 GB |

Downloads are exposed through the FastAPI allowlist endpoint `/api/downloads/{resource_id}`. This avoids copying gigabyte-scale files into the static directory and avoids exposing arbitrary paths.

---

## 6. Website and interactive display layer: `visualization`

### 6.1 Technical structure

Website project path: `<repo-root>`

Core components:

| Part | Path | Contents |
|---|---|---|
| FastAPI entry | `visualization_app/run.py` | Starts the service |
| Backend API | `visualization_app/backend/api.py` | Routes, queries, downloads, export, and gene context |
| MR catalog | `backend/mr_catalog.py` | Result-file scanning and dataset-family organization |
| Atlas store | `backend/atlas_store.py` | H5AD reading and caches for obs, UMAP, and gene expression |
| MR plot renderer | `backend/mr_*_render.py` | Volcano, forest, heatmap, and robustness plots |
| Single-cell renderer | `backend/single_cell_render.py` | Feature, density, status, and categorical single-cell plots |
| AI report | `backend/ai_report.py` + `docs/ai-context-templates` | Markdown report templates and export |
| Static pages | `visualization_app/static/*.html` | Home, eQTL, Gene browse, Bidirectional MR, Download, Help, About |
| Static JS/CSS | `static/js`, `static/css` | Page interaction and visual style |
| Tests | `tests/*.py` | API, catalog, atlas, frontend contract, renderer, and AI report tests |

Current backend Python files: 14.
Current main frontend JS files: 6.
Current CSS files: 3.
Help-page screenshot assets: 32.

### 6.2 Current main pages

| Page | Route | Function |
|---|---|---|
| Home | `/` or `/static/index.html` | Database landing page, module entry points, and project overview |
| eQTL & SC | `/eqtl` or `/static/eqtl.html` | Select an eQTL-MR dataset, filter MR results, view volcano/forest/sensitivity plots, and open single-cell gene evidence |
| Gene browse | `/browse` or `/static/browse.html` | Enter one gene, summarize MR evidence across datasets, and connect it to the single-cell atlas |
| Bidirectional MR | `/trait-mr` or `/static/trait-mr.html` | Select a phenotype/NEN bidirectional MR dataset, switch instrument thresholds, and view phenotype MR results and figures |
| Download | `/static/download.html` | Download the single-cell atlas, MR release tables, and links to external data sources |
| Help | `/help` or `/static/help.html` | Screenshot tutorials for the three workflows, including AI report export |
| About | `/about` or `/static/about.html` | Project information, summary statistics, and contact information |

### 6.3 Implemented API capabilities

Main APIs include:

- `/health`: Service health check. Returns the atlas path, n_cells, and status options.
- `/api/mr/datasets`: eQTL-MR dataset catalog.
- `/api/mr/methods`: MR method list.
- `/api/mr/query` and `/api/mr/query-async`: eQTL-MR queries.
- `/api/browse/query` and `/api/browse/query-async`: gene browse queries.
- `/api/trait-mr/datasets`: Bidirectional MR dataset catalog.
- `/api/trait-mr/query` and `/api/trait-mr/query-async`: bidirectional MR queries.
- `/api/query-jobs/{job_id}`: Asynchronous query status.
- `/api/mr/plots/{plot_type}.{fmt}`, `/api/browse/plots/{plot_type}.{fmt}`, `/api/trait-mr/plots/{plot_type}.{fmt}`: MR figure export.
- `/api/gene/{gene}/context`: Gene single-cell context.
- `/api/gene/{gene}/literature`: Gene plus NEN literature lookup.
- `/api/gene/{gene}/plots/{plot_name}.{fmt}`: Single-cell gene figures.
- `/api/*/export.xlsx`, `/api/*/export.csv`, `/api/*/export.md`: Table and AI-readable Markdown export.
- `/api/downloads/{resource_id}`: Allowlisted large-file download.

### 6.4 Current service status

The health check shows that the service is healthy:

```json
{
  "status": "ok",
  "results_root": "/data/NEN-MR/MR_analysis/results",
  "h5ad_path": "/data/NEN-MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad",
  "n_cells": 171430,
  "status_source_column": "status",
  "status_options": ["Normal", "Tumor"]
}
```

Current git status:

- branch: `master`
- relative to `origin/master`: ahead 2 commits
- recent progress includes sticky navigation, Help page text updates, direct-execution instructions in the AI report, Download page release-resource cleanup, a single-cell density Nebulosa rendering fix, and Home page visual refinement.

---

## 7. Summary of current project progress

### 7.1 Completed / usable

1. Database foundation
   - An NENIA portal-style website is in place.
   - Home, About, Help, Download, eQTL & SC, Gene browse, and Bidirectional MR form a complete navigation set.
   - The top navigation is sticky and stays visible while scrolling.

2. eQTL-MR evidence workflow
   - 10 eQTL-MR result datasets are connected.
   - Dataset selection, significance filters, and MR method filters are supported.
   - Ranked MR tables, volcano plots, forest plots, and sensitivity heatmaps are supported.
   - CSV, Excel, and Markdown export are supported.
   - Users can move from an MR table into gene-level single-cell evidence.

3. Gene browse workflow
   - Users can enter a gene and select one or more datasets.
   - Gene-level MR evidence can be summarized across datasets.
   - The same single-cell atlas evidence panel is available.
   - Gene-level AI-readable Markdown export is supported.

4. Bidirectional MR workflow
   - The page has moved from a placeholder to an active workspace.
   - Bidirectional MR results are supported for GWAS -> FinnGen and FinnGen -> UKB.
   - Instrument thresholds of `1e-6` and `5e-8` can be switched.
   - Tables, volcano plots, forest plots, sensitivity heatmaps, and CSV/Excel/Markdown export are supported.
   - MR-PRESSO and sensitivity interpretation rules are explained on the page.

5. Single-cell atlas integration
   - The final 171,430-cell atlas is connected.
   - Organ, status, and cell-type context filters are supported.
   - Gene feature, density, organ, cell-type, and status-comparison figures are supported.
   - Atlas metadata is warmed up at startup, and gene plot frames are cached, which reduces the cost of rendering large figures.
   - The density plot uses gene-specific Nebulosa renderer logic, distinct from an ordinary UMAP cell-density contour.

6. Download and release layer
   - Final QS/H5AD atlas files are exposed through the allowlisted download endpoint.
   - MR result release CSV ZIP files and XLSX workbooks have been generated.
   - The Download page uses a compact, table-first layout.
   - Prominent quick downloads use a confirmation modal so gigabyte-scale downloads are not started by accident.

7. AI-readable report export
   - eQTL & SC, Gene browse, and Bidirectional MR all support `.md` export.
   - The template asks the downstream LLM to write an English biomedical report directly, without asking the user what to do next.
   - The report includes the current query, MR evidence, the single-cell summary, tables underlying the figures, and prompts for later literature search.

8. Help and tutorial layer
   - The Help page contains three walkthroughs: eQTL & SC, Gene browse, and Bidirectional MR.
   - It includes screenshot step-by-step instructions and instructions for using AI export.

### 7.2 Still to refine / possible later work

1. Text consistency before public release
   - Database naming, version number, citation, contact information, and terms of use still need a final pass.
   - The About and Download pages still need formal release metadata before submission.

2. Final review of data sources and licenses
   - MR-raw already has a license matrix and a manifest design. Before a formal release, each raw dataset still needs a check of whether it may be redistributed, especially FinnGen and external summary statistics.
   - A public release should prefer derived MR results and source pointers over restricted raw summary statistics.

3. Result interpretation and evidence tiers
   - The website already displays FDR, sensitivity, and MR-PRESSO.
   - If a paper or a formal database release needs evidence tiers, the Tier rules in the configuration layer still need to be applied to website ranking, labels, and download tables.

4. Figures and manuscript materials
   - Figure 1A should draw the overall workflow as data sources -> registry/QC -> MR analysis -> single-cell atlas -> web portal -> export/report.
   - Figure 1B/1C can later show atlas composition, database page screenshots, or a representative gene-evidence case.

5. Deployment layer
   - A systemd service template already exists, and the local service is usable.
   - External access needs a formal domain name, HTTPS, a reverse proxy, access control, and a logging policy.

---

## 8. Figure 1A workflow drawing notes

Draw Figure 1A as six main modules from left to right. Emphasize the evidence flow from data sources through analysis, integration, the website, and outputs. Do not draw it as a website screenshot alone. Figure 1A should be the project workflow for NENIA as a whole.

### 8.1 Recommended main title

**Figure 1A. Overview of the NENIA construction and evidence workflow**

Or, more briefly:

**NENIA workflow**

### 8.2 Recommended overall structure

Use a horizontal flow with six large blocks:

1. Public genetic and molecular resources
2. NEN trait registry and data harmonization
3. Mendelian randomization analysis
4. Four-organ single-cell atlas
5. Interactive NENIA portal
6. User-facing outputs

### 8.3 Content for each block

#### Block 1: Public genetic and molecular resources

Visual elements: database and file icons.

Suggested labels:

- FinnGen R12 NEN endpoints
- GWAS Catalog / OpenGWAS cancer traits
- UKB Neale traits
- eQTL resources
- External source manifests

Meaning: the project first organizes NEN-related outcomes, traits, and gene-expression exposures from public summary statistics and QTL resources.

#### Block 2: NEN registry and harmonization

Visual elements: a checklist, standardization, and a QC funnel.

Suggested labels:

- NEN outcome registry
- Organ / histology / control definition
- Trait mapping and source-specific IDs
- Allele harmonization
- Instrument selection: 5e-8 and 1e-6
- Provenance and license checks

Meaning: NEN phenotypes cannot be merged naively. Organ, histology, control definition, source version, and license boundary must stay distinct.

#### Block 3: MR analysis layer

Visual elements: an analysis pipeline, causal arrows, and statistical icons.

Suggested labels:

- eQTL -> NEN MR
- Trait -> NEN and NEN -> Trait bidirectional MR
- IVW / MR-Egger / Weighted median / mode methods
- Sensitivity: heterogeneity, pleiotropy, MR-PRESSO
- FDR and ranked evidence tables

Meaning: this block produces the core MR result tables and the volcano, forest, and sensitivity figures shown on the website.

#### Block 4: Four-organ NEN single-cell atlas

Visual elements: a UMAP, a cell-point plot, and four-organ icons.

Suggested labels:

- 171,430 cells
- 88 samples
- Lung, pancreas, small intestine, stomach
- Tumor and normal tissues
- 12 broad cell types
- Gene expression by organ/status/cell type

Meaning: the single-cell atlas supplies tissue- and cell-type-level expression context for MR candidate genes.

#### Block 5: Interactive NENIA portal

Visual elements: a browser window or portal icon.

Suggested labels:

- eQTL & SC workspace
- Gene browse
- Bidirectional MR
- Download
- Help / About
- FastAPI + interactive frontend

Meaning: the website combines MR results and single-cell evidence in a searchable, interactive, downloadable database interface.

#### Block 6: User-facing outputs

Visual elements: download, report, and chart icons.

Suggested labels:

- Ranked MR tables
- Volcano / forest / sensitivity plots
- Single-cell gene figures
- CSV / XLSX / QS / H5AD downloads
- AI-readable Markdown reports
- Literature-search prompts

Meaning: the user receives readable, downloadable, reusable evidence that can be interpreted manually or used to generate an LLM-assisted report.

### 8.4 Recommended key arrows

Main arrow:

`Public data resources -> Registry and harmonization -> MR analysis -> NENIA portal -> Tables/Figures/Reports`

Parallel input arrow:

`Four-organ single-cell atlas -> NENIA portal`

Link from MR to single-cell data:

`Significant MR genes -> Gene-level single-cell evidence`

From the portal to outputs:

`Interactive query -> downloadable results and AI-readable report`

### 8.5 Mermaid sketch for the illustrator

```mermaid
flowchart LR
    A[Public genetic and molecular resources\nFinnGen R12 NEN endpoints\nGWAS Catalog / OpenGWAS cancer traits\nUKB Neale traits\neQTL resources] --> B[NEN registry and harmonization\nOutcome registry\nOrgan / histology / control definition\nTrait mapping\nAllele harmonization\nInstrument selection: 5e-8 and 1e-6]

    B --> C[MR analysis layer\neQTL -> NEN MR\nTrait -> NEN MR\nNEN -> Trait MR\nIVW / MR-Egger / Weighted median\nHeterogeneity / pleiotropy / MR-PRESSO\nFDR-ranked evidence tables]

    D[Four-organ single-cell atlas\n171,430 cells; 88 samples\nLung / pancreas / small intestine / stomach\nTumor and normal tissues\n12 broad cell types] --> E[Interactive NENIA portal\neQTL & SC\nGene browse\nBidirectional MR\nDownload\nHelp / About]

    C --> E

    E --> F[User-facing outputs\nRanked MR tables\nVolcano / forest / sensitivity plots\nSingle-cell gene figures\nCSV / XLSX / QS / H5AD downloads\nAI-readable Markdown reports]

    C -. significant MR genes .-> D
```

### 8.6 Drawing-style notes

- Use a clean publication workflow, and keep it simpler than a software architecture diagram.
- Use light blue or gray on the left for public genetic resources.
- Use orange or purple for the central MR analysis to emphasize causal inference.
- Use green or cyan for the single-cell atlas, with UMAP or cell-point elements.
- Use deep blue or dark green for the web portal so NENIA stands out.
- Use neutral gray plus highlighted button-style icons for the output layer to indicate download and report.
- Keep technical path names out of the figure. Paths belong in this document, and they should stay out of Figure 1A.
- Put only the most important numbers in Figure 1A: `171,430 cells`, `88 samples`, `4 organs`, `10 eQTL-MR datasets`, and `10 bidirectional MR dataset families`.

---

## 9. Short version that can be given directly to the illustrator

Draw an NENIA workflow from left to right. On the left are public data sources, including FinnGen R12 NEN endpoints, GWAS Catalog/OpenGWAS cancer traits, UKB Neale traits, and eQTL resources. The second step is the NEN trait registry and harmonization. Highlight organ, histology, control definition, trait mapping, allele harmonization, instrument selection (5e-8 and 1e-6), and provenance/license checks. The third step is MR analysis, including eQTL -> NEN MR, Trait -> NEN MR, NEN -> Trait MR, IVW/MR-Egger/Weighted median, heterogeneity, pleiotropy, MR-PRESSO, and FDR-ranked tables. In parallel, add a four-organ single-cell atlas labeled with 171,430 cells, 88 samples, lung/pancreas/small intestine/stomach, tumor and normal tissues, and 12 broad cell types. MR results and the single-cell atlas both enter the Interactive NENIA portal. The portal contains eQTL & SC, Gene browse, Bidirectional MR, Download, and Help/About. On the far right, the outputs are ranked MR tables, volcano/forest/sensitivity plots, single-cell gene figures, CSV/XLSX/QS/H5AD downloads, and AI-readable Markdown reports.

---

## 10. Current files and interfaces used for this document

This note is based mainly on the following current project files and interfaces:

- `<repo-root>/README.md`
- `/data/NEN-MR/MR-raw/docs/*.md`
- `/data/NEN-MR/MR_analysis/results/*.csv`
- `/data/NEN-MR/MR_analysis/results/双病/*.csv`
- `/data/NEN-MR/MR_analysis/results/finngen_ukb/*.csv`
- `/data/NEN-MR/MR_analysis/results/downloads/*`
- `/data/NEN-MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`
- `<repo-root>/visualization_app/backend/api.py`
- `<repo-root>/visualization_app/static/*.html`
- `<repo-root>/tests/*.py`
- Service health check: `http://127.0.0.1:18080/health`
