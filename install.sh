#!/usr/bin/env bash

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== OpenClaw Zero-Touch Deployment Installer ===${NC}"

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}[ERROR] Docker is not installed or not in your PATH. Please install Docker Engine and try again.${NC}"
    exit 1
fi

if ! docker info &> /dev/null; then
    echo -e "${RED}[ERROR] Docker daemon is not running. Please start the Docker daemon and try again.${NC}"
    exit 1
fi

echo -e "${GREEN}[OK] Docker daemon is running.${NC}"

# Check for Docker Compose
if ! docker compose version &> /dev/null && ! docker-compose version &> /dev/null; then
    echo -e "${RED}[ERROR] Docker Compose is not installed. Please install Docker Compose and try again.${NC}"
    exit 1
fi

# Initialize .env
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}[INFO] Creating .env file from .env.example...${NC}"
    cp .env.example .env
else
    echo -e "${GREEN}[OK] .env file already exists.${NC}"
fi

# Build and start services
echo -e "${YELLOW}[INFO] Building and starting OpenClaw Engine containers (in detached mode)...${NC}"

if docker compose up -d --build; then
    echo -e "${GREEN}=== Deployment Successful ===${NC}"
    echo -e "Use 'docker-compose ps' to verify all 6 containers are Up."
    echo -e "Use 'docker-compose logs -f' to view real-time logs."
else
    # Fallback to older docker-compose command if v2 compose fails/absent
    if docker-compose up -d --build; then
        echo -e "${GREEN}=== Deployment Successful ===${NC}"
    else
        echo -e "${RED}[ERROR] Deployment failed during docker-compose up.${NC}"
        exit 1
    fi
fi
