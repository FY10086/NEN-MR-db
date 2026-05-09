#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SERVICE_SRC="${REPO_ROOT}/deploy/systemd/scmr-visualization.service"
ENV_SRC="${REPO_ROOT}/deploy/systemd/scmr-visualization.env"
SERVICE_DEST="/etc/systemd/system/scmr-visualization.service"
ENV_DEST="/etc/default/scmr-visualization"

if [[ "${1:-}" == "--help" ]]; then
    cat <<'EOF'
Install the scMR Visualization systemd service.

This command copies:
  - deploy/systemd/scmr-visualization.service -> /etc/systemd/system/scmr-visualization.service
  - deploy/systemd/scmr-visualization.env -> /etc/default/scmr-visualization

Then it reloads systemd and enables the service.
EOF
    exit 0
fi

if [[ ! -f "${SERVICE_SRC}" ]]; then
    echo "Missing service template: ${SERVICE_SRC}" >&2
    exit 1
fi

if [[ ! -f "${ENV_SRC}" ]]; then
    echo "Missing env template: ${ENV_SRC}" >&2
    exit 1
fi

echo "Installing systemd service to ${SERVICE_DEST}"
sudo install -D -m 0644 "${SERVICE_SRC}" "${SERVICE_DEST}"

echo "Installing environment file to ${ENV_DEST}"
sudo install -D -m 0644 "${ENV_SRC}" "${ENV_DEST}"

echo "Reloading systemd daemon"
sudo systemctl daemon-reload

echo "Enabling and starting scmr-visualization.service"
sudo systemctl enable --now scmr-visualization.service

echo
echo "Service status:"
sudo systemctl --no-pager --full status scmr-visualization.service

echo
echo "Useful follow-up commands:"
echo "  sudo journalctl -u scmr-visualization.service -f"
echo "  curl -fsS http://127.0.0.1:18080/health"
