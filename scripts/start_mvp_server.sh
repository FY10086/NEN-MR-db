#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

export SCMR_RESULTS_ROOT="${SCMR_RESULTS_ROOT:-/home/charles/MR/MR_analysis/results}"
export SCMR_H5AD_PATH="${SCMR_H5AD_PATH:-/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad}"
export SCMR_HOST="${SCMR_HOST:-127.0.0.1}"
export SCMR_PORT="${SCMR_PORT:-8080}"

cd "${REPO_ROOT}"

echo "Stopping existing visualization_app servers..."
pkill -f "/home/charles/MR/visualization/visualization_app/run.py" 2>/dev/null || true
pkill -f "uvicorn.*visualization_app.backend.api:app" 2>/dev/null || true

echo "Starting latest visualization_app from ${REPO_ROOT}"
echo "URL: http://${SCMR_HOST}:${SCMR_PORT}/eqtl"

if command -v conda >/dev/null 2>&1; then
    exec conda run --no-capture-output -n spatial \
        python "${REPO_ROOT}/visualization_app/run.py" \
        --host "${SCMR_HOST}" \
        --port "${SCMR_PORT}"
fi

exec python3 "${REPO_ROOT}/visualization_app/run.py" \
    --host "${SCMR_HOST}" \
    --port "${SCMR_PORT}"
