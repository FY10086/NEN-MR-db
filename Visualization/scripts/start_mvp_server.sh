#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MR_ROOT="$(cd "${REPO_ROOT}/.." && pwd)"

export SCMR_MR_ROOT="${SCMR_MR_ROOT:-${MR_ROOT}}"
export SCMR_RESULTS_ROOT="${SCMR_RESULTS_ROOT:-${SCMR_MR_ROOT}/MR_analysis/results}"
export SCMR_TRAIT_RESULTS_ROOT="${SCMR_TRAIT_RESULTS_ROOT:-${SCMR_MR_ROOT}/MR_analysis/results/双病}"
export SCMR_TRAIT_EXTRA_RESULTS_ROOTS="${SCMR_TRAIT_EXTRA_RESULTS_ROOTS:-${SCMR_MR_ROOT}/MR_analysis/results/finngen_ukb}"
export SCMR_H5AD_PATH="${SCMR_H5AD_PATH:-${SCMR_MR_ROOT}/MR-scdata/four_organ_atlas/human/download_counts_v1_76samples/NENIA_v1_final.h5ad}"
export SCMR_FONT_THEME="${SCMR_FONT_THEME:-times}"
export SCMR_R_RENDER_TIMEOUT_SECONDS="${SCMR_R_RENDER_TIMEOUT_SECONDS:-45}"
export SCMR_HOST="${SCMR_HOST:-0.0.0.0}"
export SCMR_PORT="${SCMR_PORT:-18080}"
export SCMR_WORKERS="${SCMR_WORKERS:-2}"
export SCMR_CONDA_ENV="${SCMR_CONDA_ENV:-NEN}"

cd "${REPO_ROOT}"

echo "Stopping existing visualization_app servers..."
pkill -f "${REPO_ROOT}/visualization_app/run.py" 2>/dev/null || true
pkill -f "uvicorn.*visualization_app.backend.api:app" 2>/dev/null || true

echo "Starting latest visualization_app from ${REPO_ROOT}"
echo "Routes: /  /eqtl  /trait-mr  /health"
echo "Bind: http://${SCMR_HOST}:${SCMR_PORT}"
echo "Workers: ${SCMR_WORKERS}"
echo "Conda env: ${SCMR_CONDA_ENV}"

if command -v conda >/dev/null 2>&1; then
    exec conda run --no-capture-output -n "${SCMR_CONDA_ENV}" \
        python "${REPO_ROOT}/visualization_app/run.py" \
        --host "${SCMR_HOST}" \
        --port "${SCMR_PORT}" \
        --workers "${SCMR_WORKERS}"
fi

exec python3 "${REPO_ROOT}/visualization_app/run.py" \
    --host "${SCMR_HOST}" \
    --port "${SCMR_PORT}" \
    --workers "${SCMR_WORKERS}"
