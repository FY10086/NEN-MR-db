# TEST

This file records the minimum reproducible checks for the runnable MVP milestone.

## Environment

```bash
conda activate spatial
cd /home/charles/MR/visualization
export SCMR_RESULTS_ROOT=/home/charles/MR/MR_analysis/results
export SCMR_H5AD_PATH=/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
```

## 1. Unit Tests

```bash
python3 -m unittest discover -s tests -v
```

Expected:
- all tests pass
- current total is `20 tests`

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
cd /home/charles/MR/visualization
python3 visualization_app/run.py --host 127.0.0.1 --port 18080
```

Expected:
- service starts without traceback
- `/health` returns `status=ok`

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
assert payload["celltype_source_column"] == "celltype_manual"
print(payload["condition_group_options"])
print(payload["celltype_options"][:5])
PY
```

Expected:
- `default_organ == ALL`
- `celltype_source_column == celltype_manual`

## 8. Frontend Contract Smoke

```bash
python3 -m unittest tests.test_frontend_contract -v
```

Expected:
- portal homepage contract points at `visualization_app/static/index.html`
- active eQTL workspace contract points at `visualization_app/static/eqtl.html`
- homepage navigation points at `/static/about.html` and `/static/trait-mr.html`
- portal-family pages expose a shared full-width top navigation with `NEN-MRdb` on the left and menu items on the right
- about page contract includes the project statistics, contacts, and news sections without requiring a duplicated intro hero
- layout includes homepage navigation plus split views and pagination controls
- the forest card heading includes `MR Forest Plot`
- rebuilt UI still preserves the same core DOM ids used by the current SPA script

## 8.5 Dataset Catalog Selection Smoke

After opening `/eqtl` in the browser:
- click one dataset card inside `Available MR result sets`
- confirm the left `MR Dataset` select changes to the same dataset
- confirm the clicked card switches to a clearer highlighted background and the footer chip reads `Selected`
- switch datasets again and confirm the previous card drops back to the normal state

## 8.6 Figure Card Alignment And Forest Encoding Smoke

After running `Run MR Query` on `/eqtl`:
- confirm the forest card and heatmap card occupy the same on-page image-card height as the volcano card before any lightbox enlargement
- confirm the forest panel heading reads `MR Forest Plot`
- confirm the generated forest plot itself does not show a subtitle line under the title
- confirm the forest point markers use only two colors for `FDR < 0.05` vs `FDR >= 0.05`, with red for significant points and gray otherwise
- confirm the forest row backgrounds use only two non-red/non-gray colors for `OR > 1` vs `OR <= 1`
- confirm the heatmap card heading reads `MR Sensitivity Analysis`
- confirm the generated heatmap itself does not show a subtitle line under the title
- confirm the heatmap includes an upper-right `Interpretive Caution` legend with a darker gray swatch and a short cautionary note
- confirm `P` and `FDR` cells turn gray when the value is greater than `0.05`
- confirm `Heterogeneity`, `MR Egger`, and `MR-PRESSO` cells turn gray when the value is less than `0.05`
- confirm the five metrics otherwise use five distinct non-gray colors with larger text similar to the volcano plot

## 8.7 Font Consistency Smoke

After opening `/`, `/eqtl`, `/about`, and `/trait-mr` in the browser:
- confirm navigation, headings, body copy, buttons, labels, and cards all use one consistent sans-serif font family
- confirm the page no longer mixes Times-style serif text with other UI fonts
- after generating forest, volcano, and heatmap figures on `/eqtl`, confirm the plot text matches the same sans-serif visual direction as the surrounding page

## 9. Portal Route Smoke

```bash
curl -fsS http://127.0.0.1:18080/ | head
curl -fsS http://127.0.0.1:18080/eqtl | head
curl -fsS http://127.0.0.1:18080/about | head
curl -fsS http://127.0.0.1:18080/trait-mr | head
```

Expected:
- `/` returns the `NEN-MRdb` navigation homepage
- `/eqtl` returns the existing MR workspace page
- `/about` returns the project introduction page
- `/trait-mr` returns the placeholder bidirectional trait MR page
