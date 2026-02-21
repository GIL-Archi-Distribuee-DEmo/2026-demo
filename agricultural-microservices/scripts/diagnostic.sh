#!/usr/bin/env bash

# Complete diagnostic script - run this and copy-paste ALL output here

PROJECT_NAME="${PROJECT_NAME:-agricultural}"

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  DIAGNOSTIC REPORT - Agricultural Microservices               ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "Date: $(date)"
echo "Project: $PROJECT_NAME"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "1) CONTAINER STATUS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman compose --project-name "$PROJECT_NAME" ps
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "2) SUPPLIERS-SERVICE LOGS (last 500 lines)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman compose --project-name "$PROJECT_NAME" logs --tail 500 suppliers-service
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "3) API-GATEWAY LOGS (last 100 lines)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman compose --project-name "$PROJECT_NAME" logs --tail 100 api-gateway
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "4) SUPPLIERS-SERVICE - LISTENING PORTS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman exec -it "$PROJECT_NAME"-suppliers-service ss -ltnp 2>/dev/null || podman exec -it "$PROJECT_NAME"-suppliers-service netstat -tln 2>/dev/null || echo "Cannot check listening ports"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "5) TCP CONNECTION TEST (from api-gateway → suppliers-service:50051)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman exec -it "$PROJECT_NAME"-api-gateway python3 <<'PYEOF'
import socket
s = socket.socket()
try:
    s.settimeout(3)
    s.connect(('suppliers-service', 50051))
    print('✓ TCP Connection OK to suppliers-service:50051')
except Exception as e:
    print('✗ TCP Connection FAILED:', e)
finally:
    s.close()
PYEOF
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "6) ENV CHECK - SUPPLIERS_SERVICE_HOST in api-gateway"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
podman exec "$PROJECT_NAME"-api-gateway env | grep SUPPLIERS_SERVICE_HOST || echo "Variable not found"
echo ""

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  END OF DIAGNOSTIC REPORT                                     ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "✅ Copy ALL output above and paste it in the chat for analysis"
echo ""

