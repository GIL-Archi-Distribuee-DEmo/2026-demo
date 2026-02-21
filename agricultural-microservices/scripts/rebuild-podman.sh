#!/usr/bin/env bash
set -euo pipefail

# Small helper to build and bring up the stack with Podman (requires 'podman compose')
# Usage:
#   ./scripts/rebuild-podman.sh [--no-cache] [--pull] [--foreground] [extra compose args]
# Examples:
#   ./scripts/rebuild-podman.sh --no-cache
#   ./scripts/rebuild-podman.sh --pull
#   ./scripts/rebuild-podman.sh --foreground

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
COMPOSE_DIR="$REPO_ROOT/docker-compose"

# require podman compose (Podman >=4.x)
if ! command -v podman >/dev/null 2>&1; then
  echo "ERROR: podman is required but not found." >&2
  exit 1
fi

if podman compose version >/dev/null 2>&1; then
  COMPOSE_CMD="podman compose"
else
  echo "ERROR: podman compose is required (Podman >=4.x). Aborting." >&2
  exit 1
fi

# defaults
BUILD_OPTS=()
UP_OPTS=("-d")
EXTRA_ARGS=()
FOREGROUND=false
# Default project name uses timestamp to avoid collisions; can be overridden by env PROJECT_NAME
PROJECT_NAME="${PROJECT_NAME:-agricultural-$(date +%s)}"

# parse minimal args
for arg in "$@"; do
  case "$arg" in
    --no-cache)
      BUILD_OPTS+=("--no-cache")
      ;;
    --pull)
      BUILD_OPTS+=("--pull")
      ;;
    --foreground|-f)
      UP_OPTS=()
      FOREGROUND=true
      ;;
    -h|--help)
      echo "Usage: $0 [--no-cache] [--pull] [--foreground|-f] [extra compose args]"
      exit 0
      ;;
    *)
      EXTRA_ARGS+=("$arg")
      ;;
  esac
done

# Ensure arrays expand safely under set -u
: "${BUILD_OPTS[@]:-}"
: "${UP_OPTS[@]:-}"
: "${EXTRA_ARGS[@]:-}"

echo "Using compose command: $COMPOSE_CMD"
echo "Compose directory: $COMPOSE_DIR"
echo "Compose project name: $PROJECT_NAME"

ensure_compose_file() {
  if [ ! -f "$COMPOSE_DIR/docker-compose.yml" ]; then
    echo "ERROR: docker-compose.yml not found in $COMPOSE_DIR" >&2
    exit 1
  fi
}

if [ ! -d "$COMPOSE_DIR" ]; then
  echo "ERROR: compose directory not found: $COMPOSE_DIR" >&2
  exit 1
fi

cd "$COMPOSE_DIR"

ensure_compose_file

echo "Building images..."
# shellcheck disable=SC2086
$COMPOSE_CMD --project-name "$PROJECT_NAME" build ${BUILD_OPTS:+'"${BUILD_OPTS[@]}"'} ${EXTRA_ARGS:+'"${EXTRA_ARGS[@]}"'}

echo "Bringing up services..."
# Use --force-recreate to avoid stale containers/nets
# shellcheck disable=SC2086
$COMPOSE_CMD --project-name "$PROJECT_NAME" up --force-recreate ${UP_OPTS:+'"${UP_OPTS[@]}"'} ${EXTRA_ARGS:+'"${EXTRA_ARGS[@]}"'}

if [ "$FOREGROUND" = true ]; then
  echo "Services are running in foreground (press Ctrl-C to stop)"
else
  echo "Services started in background (-d). Use '$COMPOSE_CMD --project-name "$PROJECT_NAME" ps' and '$COMPOSE_CMD --project-name "$PROJECT_NAME" logs -f' to inspect."
fi

exit 0

