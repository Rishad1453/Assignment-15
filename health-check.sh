#!/bin/bash
# Production health check script

echo "=== Medical Data Intelligence System - Health Check ==="

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

HOST="${1:-localhost}"
PORT="${2:-8000}"
URL="http://$HOST:$PORT"

echo "Checking service at $URL..."
echo ""

# Check if service is running
echo -n "Service availability... "
if curl -f -s -o /dev/null $URL/health; then
    echo -e "${GREEN}✓ HEALTHY${NC}"
else
    echo -e "${RED}✗ UNHEALTHY${NC}"
    exit 1
fi

# Check API endpoints
echo "Checking endpoints..."

endpoints=(
    "GET /"
    "GET /health"
    "GET /config"
    "GET /api/v1/status"
    "GET /api/v1/examples"
)

for endpoint in "${endpoints[@]}"; do
    method=$(echo $endpoint | cut -d' ' -f1)
    path=$(echo $endpoint | cut -d' ' -f2)
    
    echo -n "  $method $path... "
    if curl -f -s -o /dev/null -X $method $URL$path; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
    fi
done

# Check database files
echo ""
echo "Checking databases..."

if [ -f "data/heart_disease.db" ]; then
    echo -e "  ${GREEN}✓${NC} heart_disease.db"
else
    echo -e "  ${RED}✗${NC} heart_disease.db (missing)"
fi

if [ -f "data/cancer.db" ]; then
    echo -e "  ${GREEN}✓${NC} cancer.db"
else
    echo -e "  ${RED}✗${NC} cancer.db (missing)"
fi

if [ -f "data/diabetes.db" ]; then
    echo -e "  ${GREEN}✓${NC} diabetes.db"
else
    echo -e "  ${RED}✗${NC} diabetes.db (missing)"
fi

# Check logs
echo ""
echo "Checking logs..."

if [ -f "logs/app.log" ]; then
    echo -e "  ${GREEN}✓${NC} app.log"
    echo "  Last 5 lines:"
    tail -5 logs/app.log | sed 's/^/    /'
else
    echo "  ${YELLOW}⚠${NC} app.log (not created yet)"
fi

echo ""
echo -e "${GREEN}=== Health Check Complete ===${NC}"
