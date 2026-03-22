# TEST

This file records the minimum reproducible checks for the current design milestone.

## Environment

```bash
conda activate spatial
cd /home/charles/MR/visualization
```

## 1. CLI Help Check

```bash
python3 cellxgene/run.py --help
```

Expected:
- command exits successfully
- help text includes `--host`, `--port`, `--workers`, `--reload`

## 2. Config Syntax Check

```bash
python3 -m py_compile cellxgene/config.py cellxgene/run.py
```

Expected:
- command exits successfully without traceback

## 3. MR Method Source Check

```bash
python3 - <<'PY'
import csv
path = '/home/charles/MR/MR_analysis/results/eQTL_GCST004746_Lung_cancer.csv'
with open(path, newline='') as fh:
    methods = []
    seen = set()
    for row in csv.DictReader(fh):
        m = row['method']
        if m not in seen:
            seen.add(m)
            methods.append(m)
print(methods)
assert methods == [
    'Inverse variance weighted',
    'MR Egger',
    'Weighted median',
    'Simple mode',
    'Weighted mode',
    'Wald ratio',
]
PY
```

Expected:
- prints 6 methods in the fixed order above

## 4. Single-Cell Field Contract Check

```bash
python3 - <<'PY'
import h5py
path = '/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad'
with h5py.File(path, 'r') as f:
    keys = set(f['obs'].keys())
    assert 'organ' in keys
    assert 'condition_group' in keys
    assert 'celltype_manual' in keys
    assert 'celltype' not in keys
print('obs field contract ok')
PY
```

Expected:
- prints `obs field contract ok`

## 5. Design/README Consistency Check

```bash
grep -n "Wald ratio" scMR_streaming_MVP_技术设计文档v3.md README.md TEST.md
grep -n "celltype_manual" scMR_streaming_MVP_技术设计文档v3.md README.md TEST.md
grep -n "Pan-cancer" scMR_streaming_MVP_技术设计文档v3.md README.md TEST.md
grep -n "organ = ALL" scMR_streaming_MVP_技术设计文档v3.md README.md TEST.md
grep -n "森林图" scMR_streaming_MVP_技术设计文档v3.md
grep -n "excel下载" scMR_streaming_MVP_技术设计文档v3.md
grep -n "Single-cell data for this cancer type is not available yet." scMR_streaming_MVP_技术设计文档v3.md
```

Expected:
- all three commands return matches

## 6. Workflow Dry-Run Regression

Current dry-run target for this milestone is document and contract consistency, not a full service startup.

```bash
python3 - <<'PY'
from pathlib import Path
root = Path('/home/charles/MR/visualization')
assert (root / 'AGENT.md').exists()
assert (root / 'README.md').exists()
assert (root / 'TEST.md').exists()
assert (root / 'scMR_streaming_MVP_技术设计文档v3.md').exists()
print('design dry-run ok')
PY
```

Expected:
- prints `design dry-run ok`
