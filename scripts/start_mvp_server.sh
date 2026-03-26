#!/usr/bin/env bash
set -euo pipefail

cd /home/charles/MR/visualization
export SCMR_RESULTS_ROOT=/home/charles/MR/MR_analysis/results
export SCMR_H5AD_PATH=/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad
exec python3 visualization_app/run.py --host 127.0.0.1 --port 18080
