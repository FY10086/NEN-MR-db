# scMR Visualization MVP

MR-guided single-cell evidence viewer for the four-organ atlas. The current implementation is a runnable MVP for filtering MR result tables, generating current-filter forest/robustness figures, and opening a gene-centered single-cell evidence canvas.

## Current Status

- Implementation milestone: runnable MVP
- Service entrypoint: `cellxgene/run.py`
- Product UI: English
- Runtime backend: `FastAPI + pandas + h5py + PIL`
- Current temporary mapping: `celltype -> celltype_manual`
- Current cancer routing rule: `(Mixed) Pan-cancer -> organ = ALL`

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
cd /home/charles/MR/visualization/cellxgene
export SCMR_RESULTS_ROOT=/home/charles/MR/MR_analysis/results
export SCMR_H5AD_PATH=/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
python3 run.py --host 127.0.0.1 --port 18080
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
