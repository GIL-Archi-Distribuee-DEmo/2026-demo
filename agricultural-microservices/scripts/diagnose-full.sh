#!/usr/bin/env bash
# Run this script and paste the ENTIRE output in the chat

set -euo pipefail

PROJECT_NAME="${PROJECT_NAME:-agricultural}"
OUTPUT_FILE="/tmp/diagnostic_${PROJECT_NAME}_$(date +%s).txt"

{
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  DIAGNOSTIC REPORT - Agricultural Microservices               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Date: $(date)"
echo "Project: $PROJECT_NAME"
echo "Output saved to: $OUTPUT_FILE"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1) CONTAINER STATUS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman compose --project-name $PROJECT_NAME ps"
echo ""
podman compose --project-name "$PROJECT_NAME" ps 2>&1 || echo "ERROR running ps"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2) SUPPLIERS-SERVICE LOGS (last 500 lines)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman compose --project-name $PROJECT_NAME logs --tail 500 suppliers-service"
echo ""
podman compose --project-name "$PROJECT_NAME" logs --tail 500 suppliers-service 2>&1 || echo "ERROR getting logs"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3) API-GATEWAY LOGS (last 100 lines)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman compose --project-name $PROJECT_NAME logs --tail 100 api-gateway"
echo ""
podman compose --project-name "$PROJECT_NAME" logs --tail 100 api-gateway 2>&1 || echo "ERROR getting logs"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "4) SUPPLIERS-SERVICE - LISTENING PORTS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman exec -it $PROJECT_NAME-suppliers-service ss -ltnp"
echo ""
podman exec -it "${PROJECT_NAME}-suppliers-service" ss -ltnp 2>/dev/null | grep -E "LISTEN|50051" || \
podman exec -it "${PROJECT_NAME}-suppliers-service" netstat -tln 2>/dev/null | grep -E "LISTEN|50051" || \
echo "Cannot check listening ports (ss/netstat failed)"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "5) TCP CONNECTION TEST (from api-gateway → suppliers-service:50051)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman exec -it $PROJECT_NAME-api-gateway python3 (socket test)"
echo ""
podman exec -it "${PROJECT_NAME}-api-gateway" python3 <<'PYEOF' 2>&1 || echo "ERROR running python test"
import socket
s = socket.socket()
try:
    s.settimeout(3)
    s.connect(('suppliers-service', 50051))
    print('✓ TCP Connection OK to suppliers-service:50051')
except Exception as e:
    print('✗ TCP Connection FAILED:', type(e).__name__, '-', e)
finally:
    s.close()
PYEOF
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "6) ENV CHECK - SUPPLIERS_SERVICE_HOST in api-gateway"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Command: podman exec $PROJECT_NAME-api-gateway env | grep SUPPLIERS"
echo ""
podman exec "${PROJECT_NAME}-api-gateway" env 2>&1 | grep -i suppliers || echo "Variable not found"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "7) PRODUCTS-SERVICE LOGS (last 50 lines - for comparison)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman compose --project-name "$PROJECT_NAME" logs --tail 50 products-service 2>&1 | tail -30 || echo "ERROR"
echo ""

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  END OF DIAGNOSTIC REPORT                                     ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

} | tee "$OUTPUT_FILE"

echo ""
echo "✅ Diagnostic report saved to: $OUTPUT_FILE"
echo "✅ Full output shown above - copy and paste in chat for analysis"
echo ""

