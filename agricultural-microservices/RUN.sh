#!/usr/bin/env bash

# 🚀 RUN THIS SCRIPT TO START THE AGRICULTURAL MICROSERVICES STACK
# Usage: bash RUN.sh [--foreground] [--no-cache]

set -euo pipefail

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║    Agricultural Microservices - One-Command Deployment        ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_NAME="${PROJECT_NAME:-agricultural}"

cd "$REPO_ROOT"

echo "Repository: $REPO_ROOT"
echo "Project: $PROJECT_NAME"
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."
echo ""

if ! command -v podman &> /dev/null; then
  echo "❌ ERROR: podman is not installed"
  echo "   Install: brew install podman"
  echo "   Then: podman machine init && podman machine start"
  exit 1
fi

if ! podman compose version &> /dev/null; then
  echo "❌ ERROR: podman compose is not available"
  echo "   Make sure you have Podman v4+ installed"
  exit 1
fi

echo "✓ podman $(podman --version | cut -d' ' -f3)"
echo "✓ podman compose $(podman compose version | cut -d' ' -f3)"
echo ""

# Run deploy script
echo "🚀 Starting deployment..."
echo ""

if [ -f "$REPO_ROOT/deploy.sh" ]; then
  bash "$REPO_ROOT/deploy.sh" "$@"
else
  echo "❌ ERROR: deploy.sh not found in $REPO_ROOT"
  exit 1
fi

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  ✅ Deployment Complete!                                       ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📖 Next Steps:"
echo ""
echo "   1️⃣  Wait 60 seconds for all services to be ready"
echo ""
echo "   2️⃣  Test GraphQL API:"
echo "       → Browser: http://localhost:8080/graphql"
echo "       → Or: curl http://localhost:8080/"
echo ""
echo "   3️⃣  View logs:"
echo "       podman compose --project-name $PROJECT_NAME logs -f api-gateway"
echo ""
echo "   4️⃣  Check service status:"
echo "       podman compose --project-name $PROJECT_NAME ps"
echo ""
echo "📚 Full documentation: See QUICKSTART.md or DEPLOYMENT_GUIDE.md"
echo ""

