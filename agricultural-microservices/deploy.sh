#!/usr/bin/env bash
set -euo pipefail

# Complete deployment automation script for agricultural-microservices
# Usage: ./deploy.sh [--foreground] [--no-cache]

PROJECT_NAME="${PROJECT_NAME:-agricultural}"
FOREGROUND=false
BUILD_OPTS=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --foreground|-f) FOREGROUND=true; shift ;;
    --no-cache) BUILD_OPTS="--no-cache"; shift ;;
    -h|--help) echo "Usage: $0 [--foreground] [--no-cache]"; exit 0 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_DIR="$REPO_ROOT/docker-compose"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Agricultural Microservices - Complete Deployment Script      ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Project: $PROJECT_NAME"
echo "Repository: $REPO_ROOT"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PHASE 1: Cleanup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

cd "$COMPOSE_DIR"

echo "[1.1] Stopping and removing old containers..."
podman compose --project-name "$PROJECT_NAME" down --volumes 2>/dev/null || echo "  ℹ️  No containers to clean"

echo "[1.2] Waiting 2 seconds..."
sleep 2

echo "✓ Cleanup complete"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PHASE 2: Build Docker images"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo "[2.1] Building images (this may take 2-3 minutes)..."
podman compose --project-name "$PROJECT_NAME" build $BUILD_OPTS

echo "✓ Build complete"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "PHASE 3: Start services"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ "$FOREGROUND" = true ]; then
  echo "[3.1] Starting services in FOREGROUND mode..."
  echo ""
  echo "ℹ️  Logs will appear below. Wait ~60 seconds for all services to be ready."
  echo ""
  podman compose --project-name "$PROJECT_NAME" up --force-recreate
else
  echo "[3.1] Starting services in BACKGROUND mode..."
  podman compose --project-name "$PROJECT_NAME" up --force-recreate -d

  echo "[3.2] Waiting for services to be ready..."
  sleep 30

  echo "[3.3] Checking container status..."
  echo ""
  podman compose --project-name "$PROJECT_NAME" ps
  echo ""

  echo "✓ Services started in background"
  echo ""
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo "NEXT STEPS"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo ""
  echo "Follow logs: podman compose --project-name $PROJECT_NAME logs -f api-gateway"
  echo ""
fi

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  Deployment Script Complete                                   ║"
echo "╚════════════════════════════════════════════════════════════════╝"

