#!/bin/bash

# Quick Start Script for Agricultural Microservices
# This script helps you get started quickly

set -e

echo "🌾 Agricultural Microservices - Quick Start"
echo "==========================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

command -v podman >/dev/null 2>&1 || { echo "❌ Podman is required but not installed. Aborting." >&2; exit 1; }
# require the built-in podman compose (Podman >=4.x)
if podman compose version >/dev/null 2>&1; then
  COMPOSE_CMD="podman compose"
else
  echo "❌ podman compose is required (Podman >=4.x). Aborting." >&2
  exit 1
fi

command -v python3 >/dev/null 2>&1 || { echo "❌ Python 3 is required but not installed. Aborting." >&2; exit 1; }

echo "✅ All prerequisites found!"
echo ""

# Step 1: Generate gRPC code
echo "🔧 Step 1: Generating gRPC code from proto files..."
pip3 install grpcio-tools protobuf --quiet

python3 -m grpc_tools.protoc \
    -I./protos \
    --python_out=./protos \
    --grpc_python_out=./protos \
    ./protos/product.proto ./protos/supplier.proto

echo "✅ gRPC code generated"
echo ""

# Step 2: Build and start services
echo "🐳 Step 2: Building and starting containers with Podman..."
cd docker-compose
# shellcheck disable=SC2086
$COMPOSE_CMD up --build -d

echo "⏳ Waiting for services to be ready (60 seconds)..."
sleep 60

# Step 3: Check service health
echo "🏥 Step 3: Checking service health..."

check_service() {
    local url=$1
    local name=$2
    if curl -sf "$url" > /dev/null 2>&1; then
        echo "✅ $name is healthy"
    else
        echo "⚠️  $name is not responding yet"
    fi
}

check_service "http://localhost:8000/health" "Products Service"
check_service "http://localhost:8001/health" "Suppliers Service"
check_service "http://localhost:8080/" "API Gateway"

echo ""
echo "🎉 All services are starting up!"
echo ""
echo "📍 Access Points:"
echo "   - GraphQL Playground: http://localhost:8080/graphql"
echo "   - Kafka UI (AKHQ):    http://localhost:8085"
echo "   - Prometheus:         http://localhost:9090"
echo "   - Grafana:            http://localhost:3000 (admin/admin)"
echo "   - Jaeger:             http://localhost:16686"
echo ""
echo "📚 Next Steps:"
echo "   1. Open GraphQL Playground: http://localhost:8080/graphql"
echo "   2. Create a supplier (see DEPLOYMENT_GUIDE.md for examples)"
echo "   3. Create products for that supplier"
echo "   4. Check Jaeger for distributed traces"
echo "   5. Check Prometheus for metrics"
echo ""
echo "📖 For detailed testing instructions, see DEPLOYMENT_GUIDE.md"
echo ""
echo "🛑 To stop all services: cd docker-compose && $COMPOSE_CMD down"
echo ""
