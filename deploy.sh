#!/bin/bash
# Production deployment script for Medical Data Intelligence System

set -e

echo "=== Medical Data Intelligence System - Deployment Script ==="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v docker &> /dev/null; then
    echo -e "${RED}Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Docker Compose is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker and Docker Compose found${NC}"

# Check environment file
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env from .env.example...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env with your configuration${NC}"
    exit 1
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p logs backups data

# Build images
echo -e "\n${YELLOW}Building Docker images...${NC}"
docker-compose build --no-cache

# Start services
echo -e "\n${YELLOW}Starting services...${NC}"
docker-compose up -d

# Wait for service to be ready
echo -e "\n${YELLOW}Waiting for service to be ready...${NC}"
sleep 10

# Check health
echo -e "\n${YELLOW}Checking health...${NC}"
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Service is healthy${NC}"
else
    echo -e "${RED}✗ Service health check failed${NC}"
    docker-compose logs api
    exit 1
fi

# Run tests
echo -e "\n${YELLOW}Running tests...${NC}"
docker-compose exec -T api python -m unittest discover -s tests -p "test_*.py" 2>&1 | tail -20

# Show status
echo -e "\n${GREEN}=== Deployment Successful ===${NC}"
echo -e "${GREEN}✓ API running on http://localhost:8000${NC}"
echo -e "${GREEN}✓ Documentation: http://localhost:8000/docs${NC}"
echo -e "${GREEN}✓ Health check: http://localhost:8000/health${NC}"
echo -e "\n${YELLOW}View logs: docker-compose logs -f api${NC}"
echo -e "${YELLOW}Stop services: docker-compose down${NC}"
