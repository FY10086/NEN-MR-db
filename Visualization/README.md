# NENIA Visualization

NENIA is a FastAPI-based web application for exploring eQTL Mendelian randomization results together with a single-cell atlas. It provides:

- a portal homepage
- eQTL-MR result filtering and figure export
- bidirectional trait MR result filtering and figure export
- gene-centered single-cell UMAP / density / status / cell-type plots
- Excel, CSV, PNG, PDF, and AI-ready Markdown exports

This directory contains the NENIA web application. Large MR result files, single-cell objects, generated download bundles, runtime databases, logs, and API credentials must stay outside Git.

## Repository Layout

- `visualization_app/run.py`: server entrypoint
- `visualization_app/backend/`: FastAPI routes, MR catalogs, renderers, job store, and single-cell data access
- `visualization_app/static/`: frontend HTML, CSS, JavaScript, images, and vendored browser assets
- `visualization_app/docs/ai-context-templates/`: Markdown templates used by export endpoints
- `deploy/systemd/`: public deployment templates
- `scripts/start_mvp_server.sh`: local foreground startup helper
- `tests/`: API, rendering, catalog, and frontend contract tests

## Data Contract

Prepare the external data directory with this structure:

```text
/data/NEN-MR/
  MR_analysis/
    results/
      eQTL_*.csv
      双病/
      finngen_ukb/
      downloads/
  MR-scdata/
    four_organ_atlas/
      human/
        download_counts_v1_76samples/
          NENIA_v1_final.h5ad
          NENIA_v1_final.qs
          NENIA_v1_input.h5ad
          NENIA_v1_input.qs
```

Required application inputs:

- `SCMR_RESULTS_ROOT`: directory containing eQTL MR result CSV files
- `SCMR_TRAIT_RESULTS_ROOT`: directory containing bidirectional trait MR result files
- `SCMR_TRAIT_EXTRA_RESULTS_ROOTS`: optional extra trait MR result directories, separated by the OS path separator
- `SCMR_H5AD_PATH`: single-cell atlas `.h5ad`

The app expects the single-cell metadata to include usable organ, status/condition, and cell-type fields. It checks common field names such as `organ`, `status`, `condition_group`, `cell_type`, and `celltype_manual`.

The v1.0 download catalog contains 76 samples. In download_counts_v1_76samples the input files retain 281,989 cells, and NENIA_v1_final.qs and NENIA_v1_final.h5ad contain the same 206,434 final cells. Both formats contain RNA counts. The browser reads labels and UMAP from the downloadable final H5AD.

## Local Startup

Create an environment with Python packages used by the backend:

```bash
conda create -n NEN python=3.11
conda activate NEN
pip install -r requirements.txt
npm install
```

Install R packages if you want R-rendered figures:

```r
install.packages(c("ggplot2", "dplyr", "tidyr", "ggsci", "patchwork"))
```

Start the application:

```bash
git clone https://github.com/FY10086/NEN-MR-db.git
cd NEN-MR-db/Visualization

export SCMR_MR_ROOT=/data/NEN-MR
export SCMR_RESULTS_ROOT=/data/NEN-MR/MR_analysis/results
export SCMR_TRAIT_RESULTS_ROOT=/data/NEN-MR/MR_analysis/results/双病
export SCMR_TRAIT_EXTRA_RESULTS_ROOTS=/data/NEN-MR/MR_analysis/results/finngen_ukb
export SCMR_H5AD_PATH=/data/NEN-MR/MR-scdata/four_organ_atlas/human/download_counts_v1_76samples/NENIA_v1_final.h5ad
export SCMR_FONT_THEME=times

bash scripts/start_mvp_server.sh
```

Open:

- `http://127.0.0.1:18080/`
- `http://127.0.0.1:18080/eqtl`
- `http://127.0.0.1:18080/trait-mr`
- `http://127.0.0.1:18080/health`

## Optional AI Chat

AI chat stays off until a deployment sets its provider address, model, and API key outside this repository. This repository does not contain credentials or provider addresses. The Help pages describe the assistant used on the running site. A daily limit applies per IP address and resets at 00:00 UTC. The Markdown export can still be downloaded and used with a model of your choice.

## Systemd Deployment

The files in `deploy/systemd/` are templates. Before installing, adjust:

- service user and group
- `WorkingDirectory`
- `ExecStart`
- data paths in `/etc/default/scmr-visualization`
- optional conda/Python/R library paths

Then install:

```bash
sudo install -D -m 0644 deploy/systemd/scmr-visualization.service /etc/systemd/system/scmr-visualization.service
sudo install -D -m 0644 deploy/systemd/scmr-visualization.env /etc/default/scmr-visualization
sudo systemctl daemon-reload
sudo systemctl enable --now scmr-visualization.service
```

## Verification

Run the focused contract tests:

```bash
python -m pytest tests
npm run check:frontend
```

Useful manual checks:

```bash
curl -fsS http://127.0.0.1:18080/health
curl -fsS http://127.0.0.1:18080/api/mr/datasets
curl -fsS http://127.0.0.1:18080/api/trait-mr/datasets
```

## Privacy And Git Hygiene

Do not commit:

- `.env` or machine-specific environment files
- API keys, provider URLs, access tokens, or passwords
- `var/`, `runtime/`, logs, SQLite job stores, quotas, and PID files
- large single-cell objects and MR result bundles
- private server IPs, usernames, or absolute local paths

Before publishing, run:

```bash
rg -n --hidden -S "(api[_-]?key|secret|token|password|Authorization|Bearer|OPENAI|SCMR_LLM|/home/|10\\.66\\.|recordcode)" .
git status --short
```
