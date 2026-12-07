# TEST

This file records the minimum reproducible checks for the runnable MVP milestone.

## Environment

```bash
conda activate NEN
cd <repo-root>
export SCMR_RESULTS_ROOT=/data/NEN-MR/MR_analysis/results
export SCMR_TRAIT_RESULTS_ROOT=/data/NEN-MR/MR_analysis/results/双病
export SCMR_H5AD_PATH=/data/NEN-MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
export SCMR_FONT_THEME=times
```

## 1. Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

Expected:
- all tests pass
- test count may change as module contract tests are added; prefer the focused commands below when validating a narrow AI export change

Focused download-contract check:

```bash
python3 -m unittest tests.test_download_contract
```

Expected:
- the final QS/H5AD routes resolve to `download_release_v1/final.*`
- the 282,494-cell QC QS/H5AD routes resolve to `download_release_v1/intermediate.*`

Focused AI Markdown export checks:

```bash
python3 -m unittest tests.test_ai_report tests.test_mr_catalog tests.test_route_contracts
python3 -m py_compile visualization_app/backend/ai_report.py
curl -sS 'http://127.0.0.1:18080/api/trait-mr/export.md?dataset_id=GCST004746_Lung_cancer&iv_strength=-6&significance_mode=none&methods=ALL' | rg -n 'Selected top risk/protective|discussion_focus_group|clinical_feature_readable_label|OR > 1|OR < 1|return to the NENIA database|final report in English'
curl -sS 'http://127.0.0.1:18080/api/browse/export.md?gene=RET&dataset_id=all&significance_mode=none&methods=ALL' | head -40
```

Expected:
- `test_ai_report` confirms Bidirectional MR AI exports only the compact selected table: OR > 1 risk-direction top five plus OR < 1 protective-direction top five
- generated Bidirectional MR Markdown includes the selected-result section, `discussion_focus_group`, `clinical_feature_readable_label`, and the instruction to return to the NENIA database for other clinical features
- generated Markdown begins with `DIRECT LLM TASK - READ FIRST` and a visible `Direct task for the LLM` section that tells the LLM to produce the English report immediately rather than asking the user what task to perform

## 2. CLI Help Check

```bash
python3 visualization_app/run.py --help
```

Expected:
- command exits successfully
- help text includes `--host`, `--port`, `--workers`, `--reload`

## 2.5 Frontend Script Syntax Check

```bash
npm run check:frontend
```

Expected:
- JS syntax check exits successfully

## 3. Service Startup Smoke

```bash
cd <repo-root>
python3 visualization_app/run.py --host 127.0.0.1 --port 18080
```

Expected:
- service starts without traceback
- `/health` returns `status=ok`

## 3.5 Deployment Asset Smoke

```bash
cd <repo-root>
python3 visualization_app/run.py --help
bash scripts/install_systemd_service.sh --help
systemd-analyze verify deploy/systemd/scmr-visualization.service
```

Expected:
- `run.py --help` still exits successfully
- `install_systemd_service.sh` is present and executable by `bash`
- the systemd unit verifies without syntax errors

## 4. Health Check

```bash
curl -fsS http://127.0.0.1:18080/health
```

Expected:
- JSON includes:
  - `status: ok`
  - `results_root`
  - `h5ad_path`
  - `n_cells`

## 5. Pan-cancer MR Query Smoke

```bash
python3 - <<'PY'
import json
import urllib.request

body = json.dumps({
    "dataset_id": "eQTL_GCST90477252_Mix_cancer.csv",
    "significance_mode": "fdr",
    "significance_threshold": 0.05,
    "methods": ["ALL"],
}).encode()
req = urllib.request.Request(
    "http://127.0.0.1:18080/api/mr/query",
    data=body,
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=60) as r:
    payload = json.load(r)
print(payload["row_count"], payload["default_organ"])
print(payload["rows"][0]["gene"], payload["rows"][0]["method"])
PY
```

Expected:
- query succeeds
- `default_organ` is `ALL`
- missing robustness metrics no longer trigger JSON serialization failures

## 6. Plot/Export Smoke

```bash
curl -fsS -o /tmp/mr_forest.png "http://127.0.0.1:18080/api/mr/plots/forest.png?dataset_id=eQTL_GCST90477252_Mix_cancer.csv&significance_mode=fdr&significance_threshold=0.05&methods=ALL"
curl -fsS -o /tmp/mr_robustness.png "http://127.0.0.1:18080/api/mr/plots/robustness.png?dataset_id=eQTL_GCST90477252_Mix_cancer.csv&significance_mode=fdr&significance_threshold=0.05&methods=ALL"
curl -fsS -o /tmp/mr_results.xlsx "http://127.0.0.1:18080/api/mr/export.xlsx?dataset_id=eQTL_GCST90477252_Mix_cancer.csv&significance_mode=fdr&significance_threshold=0.05&methods=ALL"
curl -fsS -o /tmp/gene_canvas.png "http://127.0.0.1:18080/api/gene/CLEC4F/export.png?organ=ALL"
curl -fsS -o /tmp/gene_canvas.pdf "http://127.0.0.1:18080/api/gene/CLEC4F/export.pdf?organ=ALL"
ls -lh /tmp/mr_forest.png /tmp/mr_robustness.png /tmp/mr_results.xlsx /tmp/gene_canvas.png /tmp/gene_canvas.pdf
```

Expected:
- all files are created and non-empty
- the single-cell Organ, Status, and Celltype panels render categorical colors through `ggsci::scale_color_d3("category20", na.value = "grey80")`

## 7. Contract Check

```bash
python3 - <<'PY'
import json
import urllib.request

with urllib.request.urlopen(
    "http://127.0.0.1:18080/api/gene/CLEC4F/context?dataset_id=eQTL_GCST90477252_Mix_cancer.csv",
    timeout=30,
) as r:
    payload = json.load(r)
assert payload["default_organ"] == "ALL"
assert "Natural killer cell" not in payload["celltype_options"]
assert "CD8 T cell" in payload["celltype_options"]
print(payload["status_options"])
print(payload["celltype_options"][:5])

with urllib.request.urlopen(
    "http://127.0.0.1:18080/api/gene/CLEC4F/literature",
    timeout=30,
) as r:
    literature = json.load(r)
assert literature["query"] == "Neuroendocrine AND CLEC4F"
assert literature["source"] in {"Europe PMC", "Crossref", "Manual search"}
assert "pubmed.ncbi.nlm.nih.gov" in literature["pubmed_url"]
assert isinstance(literature["articles"], list)
print(literature["count"], literature["error"])
PY
```

Expected:
- `default_organ == ALL`
- `celltype_options` contains `CD8 T cell`
- `celltype_options` does not contain `Natural killer cell`
- gene literature response includes the PubMed search URL and either a numeric count or a graceful manual-check message; automatic records are restricted to title/abstract matches for both the selected gene and NEN/neuroendocrine wording

## 8. Frontend Contract Smoke

```bash
python3 -m unittest tests.test_frontend_contract -v
```

Expected:
- portal homepage contract points at `visualization_app/static/index.html`
- active eQTL workspace contract points at `visualization_app/static/eqtl.html`
- homepage navigation points at `/static/about.html` and `/static/trait-mr.html`
- portal-family pages expose a shared full-width top navigation with `NENIA` on the left and menu items on the right
- about page contract includes the project statistics, contacts, and news sections without requiring a duplicated intro hero
- layout includes homepage navigation plus split views and pagination controls
- the volcano card heading includes `MR Volcano Plot`
- the forest card heading includes `MR Forest Plot`
- rebuilt UI still preserves the same core DOM ids used by the current SPA script

## 8.5 Dataset Catalog Selection Smoke

After opening `/eqtl` in the browser:
- click one dataset card inside `Available MR result sets`
- confirm the single-cell status chip reads `SC Data +` for datasets with single-cell data and `SC Data -` otherwise
- confirm the left `MR Dataset` select changes to the same dataset
- confirm the clicked card switches to a clearer highlighted background and the footer chip reads `Selected`
- switch datasets again and confirm the previous card drops back to the normal state

## 8.6 Figure Card Alignment And MR Figure Encoding Smoke

After running `Run MR Query` on `/eqtl`:
- confirm the forest card and heatmap card occupy the same on-page image-card height as the volcano card before any lightbox enlargement
- confirm the volcano panel heading reads `MR Volcano Plot`
- confirm the forest panel heading reads `MR Forest Plot`
- confirm the generated forest plot itself does not show a subtitle line under the title
- confirm the `Highlighted Genes` / `Selected Genes` labels sit on one horizontal baseline across all three cards
- confirm the three gene input boxes also sit on one horizontal baseline across all three cards
- confirm the forest point markers use only two colors for `FDR < 0.05` vs `FDR >= 0.05`, with red for significant points and gray otherwise
- confirm the forest row backgrounds use only two non-red/non-gray colors for `OR > 1` vs `OR <= 1`
- confirm the heatmap card heading reads `MR Sensitivity Analysis`
- confirm the generated heatmap itself does not show a subtitle line under the title
- confirm the heatmap no longer shows any `Data in the...` helper subtitle text near the title area
- confirm the heatmap legend sits on the right side of the full heatmap body
- confirm the legend includes a highlighted swatch labeled `p<0.05`
- confirm the heatmap no longer includes `P` or `FDR` columns
- confirm `Heterogeneity`, `MR Egger`, and `MR-PRESSO` cells use the highlighted swatch when the value is less than `0.05`
- confirm `Heterogeneity`, `MR Egger`, and `MR-PRESSO` cells from `0.05` to `1` follow a red `1` to white to blue `0.05` gradient
- confirm the `1` and `0.05` labels sit to the right of the color bar instead of above or below it
- confirm all heatmap numeric labels use one consistent dark text color with larger typography

## 8.7 Font Consistency Smoke

After opening `/`, `/eqtl`, `/about`, and `/trait-mr` in the browser:
- confirm navigation, headings, body copy, buttons, labels, and cards all use one consistent Times-style serif font family
- confirm the page no longer mixes sans-serif UI text with Times-style serif text
- after generating forest, volcano, and heatmap figures on `/eqtl`, confirm the plot text matches the same Times-style visual direction as the surrounding page

## 8.8 Help Walkthrough Smoke

After opening `/static/help.html` in the browser:
- confirm the Help page remains English-only and visually aligned with the existing portal card system
- confirm `eQTL & SC` includes Step 5 for atlas context filters and Step 7 for exporting AI-ready Markdown
- confirm `Gene browse` includes the updated Step 3 dataset-scope screenshot and Step 5 for exporting AI-ready Markdown
- confirm `Bidirectional MR` includes Step 4 for exporting AI-ready Markdown
- confirm the AI export steps explain that the downloaded `.md` file can be provided directly to an LLM for interpretation and analysis

## 9. Portal Route Smoke

```bash
curl -fsS http://127.0.0.1:18080/ | head
curl -fsS http://127.0.0.1:18080/eqtl | head
curl -fsS http://127.0.0.1:18080/about | head
curl -fsS http://127.0.0.1:18080/trait-mr | head
```

Expected:
- `/` returns the `NENIA` navigation homepage
- `/eqtl` returns the existing MR workspace page
- `/about` returns the project introduction page
- `/trait-mr` returns the active bidirectional MR workspace page

## 10. Bidirectional MR API Smoke

```bash
python3 - <<'PY'
import json
import urllib.request

body = json.dumps({
    "dataset_id": "GCST004746_Lung_cancer",
    "iv_strength": "-6",
    "significance_mode": "fdr",
    "significance_threshold": 0.05,
    "methods": ["ALL"],
}).encode()
req = urllib.request.Request(
    "http://127.0.0.1:18080/api/trait-mr/query",
    data=body,
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=60) as r:
    payload = json.load(r)
print(payload["dataset_id"], payload["iv_strength"], payload["row_count"])
print(payload["rows"][0]["direction"], payload["rows"][0]["method"])
PY
```

Expected:
- query succeeds against `/data/NEN-MR/MR_analysis/results/双病`
- the response resolves the selected dataset family plus the chosen `-6` or `-8` instrument file
- `direction` is present in the returned rows and the figure/export hrefs include `iv_strength`

For the FinnGen+UKB extension, repeat with:

```json
{
  "dataset_id": "C3_LUNG_NEUROENDO_EXALLC",
  "iv_strength": "1e-06",
  "significance_mode": "none",
  "significance_threshold": null,
  "methods": ["ALL"]
}
```

Expected:
- query succeeds against `/data/NEN-MR/MR_analysis/results/finngen_ukb`
- the response resolves `C3_LUNG_NEUROENDO_EXALLC_1e-06.csv`
- the dataset remains grouped with the `1e-08` option in the frontend threshold selector

## 11. Bidirectional MR Frontend Smoke

After opening `/trait-mr` in the browser:
- confirm the left rail contains only `Search` and `Results`
- confirm the sidebar includes `MR Dataset`, `Instrument Threshold`, `Significance`, `Threshold`, and `MR Methods`
- switch `Instrument Threshold` between `10^-6` and `10^-8` and confirm the snapshot panel updates
- select a FinnGen+UKB cancer card and confirm the threshold selector shows `10^-6` and `10^-8` from `1e-06` / `1e-08`
- run a query and confirm the results table shows `Direction` and `Outcome` columns instead of the eQTL gene link column
- confirm the volcano, forest, and heatmap cards load without opening a gene view
- if one figure takes too long to render with `Rscript`, confirm the page still recovers with a PNG rendered by the PIL fallback instead of leaving the remaining panels permanently loading
- confirm the server no longer logs the trait forest `falling back to PIL renderer` warning during the normal `/trait-mr` forest and heatmap render path, so the exported figure is coming from the R renderer again

## 12. systemd Persistent Service Smoke

Run on the Linux host with `sudo`:

```bash
cd <repo-root>
bash scripts/install_systemd_service.sh
sudo systemctl is-enabled scmr-visualization.service
sudo systemctl status --no-pager scmr-visualization.service
curl -fsS http://127.0.0.1:18080/health
```

Expected:
- the unit installs to `/etc/systemd/system/scmr-visualization.service`
- the environment file installs to `/etc/default/scmr-visualization`
- `systemctl is-enabled` returns `enabled`
- the service is `active (running)`
- `/health` returns `status: ok`

## 13. Temporary Public Access Smoke

From another computer on the public internet:

```bash
curl -I "http://<server-public-ip>:18080/"
curl -I "http://<server-public-ip>:18080/eqtl"
curl -I "http://<server-public-ip>:18080/trait-mr"
```

Expected:
- each route returns an HTTP success status
- the browser can load the portal, eQTL workspace, and trait MR workspace over the public IP


## 2026-11-16 phenotype presentation rollback

At the user request, reverted the 2026-11-12 phenotype presentation revision using its verified pre-change snapshots. Unrelated existing changes and raw MR data were preserved. Rollback backup and validation records: `var/phenotype-rollback-20261116-151700`.

Rollback validation: CLI --help passed; full catalog dry run covered 615,868 eQTL and 268,880 trait MR rows; all 30 raw SHA256 values unchanged. Backend health, public eQTL, browse, trait-MR, dataset catalog and eQTL query passed (173 rows). Main service and four workers restarted and active. Restored snapshot tests: 25/27 passed; two literal-text failures in download and trait-MR frontend contracts remain in the pre-change version (full log in rollback folder). Public /health returns 404; backend /health returns 200.

AI chat: run python -m unittest discover -s tests -p test_ai_chat_retry.py. On all three chat pages verify elapsed waiting time, final answer, and status cleanup after errors.

With isolated credentials, check that website chat resolves to OpenAI even when a DeepSeek credential exists. Check both providers separately with the comparison runner.

Verify that Download answer (.md) saves the selected assistant response and that both comparison models receive the same English system prompt.

## Single-cell download release v2

Run the download contract and download-page tests. Issue a GET with Range: bytes=0-15 for each of the four public single-cell resources. Confirm the response is 206 and verify the attachment filename, byte length and signature against the release manifest. The two prefiltered aliases resolve to the input files.

Validate the final atlas download names, HTTP range responses, and the expression browser against NENIA_v1_final.h5ad after a single-cell release.

For input releases, verify the intermediate and prefiltered download aliases, identical metadata for retained cells, and explicit missing QC scores for cells below the screening threshold.
