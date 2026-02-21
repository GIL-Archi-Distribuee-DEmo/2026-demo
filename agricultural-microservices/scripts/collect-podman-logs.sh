#!/usr/bin/env bash
set -euo pipefail

# Collect logs + inspect info for api-gateway (and fallback)
# Usage:
#   PROJECT_NAME=agricultural ./scripts/collect-podman-logs.sh

PROJECT_NAME="${PROJECT_NAME:-agricultural}"
COMPOSE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/docker-compose"

echo "Collecting Podman/Compose diagnostics for project: $PROJECT_NAME"
echo "Compose dir: $COMPOSE_DIR"

echo
echo "1) podman version"
podman version || true

echo
echo "2) podman compose version (provider)"
if podman compose version >/dev/null 2>&1; then
  podman compose version || true
else
  echo "podman compose not available or external provider in use" || true
fi

echo
echo "3) podman pod ls"
podman pod ls || true

echo
echo "4) podman network ls"
podman network ls || true

echo
# Try compose logs first
if [ -d "$COMPOSE_DIR" ]; then
  cd "$COMPOSE_DIR"
  echo "5) podman compose --project-name $PROJECT_NAME logs --tail 500 api-gateway"
  podman compose --project-name "$PROJECT_NAME" logs --tail 500 api-gateway || true
fi

echo
echo "6) fallback: podman ps -a --filter name=api-gateway --format json"
podman ps -a --filter name=api-gateway --format json || true

echo
echo "7) podman ps -a --format json | grep api-gateway (raw list)"
podman ps -a --format json | sed -n '1,240p' | grep -C3 -i api-gateway || true

echo
# Try to find container id for api-gateway
CID="$(podman ps -a --filter name=api-gateway --format '{{.ID}}' || true)"
if [ -n "$CID" ]; then
  echo "8) podman inspect $CID"
  podman inspect "$CID" || true
  echo
  echo "9) podman logs $CID --tail 500"
  podman logs "$CID" --tail 500 || true
else
  echo "No container named 'api-gateway' found via podman ps -a --filter name=api-gateway"
  echo "Listing all containers (short):"
  podman ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}' || true
fi

echo
echo "Diagnostics complete. If you need help analysing the logs, copy the output and share it."

