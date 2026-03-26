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
- active frontend contract points at `visualization_app/static/index.html`
- layout includes split views and pagination controls
- rebuilt UI still preserves the same core DOM ids used by the current SPA script
