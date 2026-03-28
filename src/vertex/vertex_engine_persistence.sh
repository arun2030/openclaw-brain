#!/bin/bash

# Vertex Engine Persistence Script
# Runs automatically to ensure Vertex Engine stays operational

cd /Users/arun/.openclaw/workspace/vertex_engine

# Check if database exists, create if not
if [ ! -f graph.db ]; then
    echo "Creating fresh Vertex Engine database..."
    sqlite3 graph.db < schema.sql
    echo "✅ Database initialized"
fi

# Check if LiteLLM is accessible
echo "Checking LiteLLM connectivity..."
if curl -s http://localhost:4000/v1/models > /dev/null 2>&1; then
    echo "✅ LiteLLM accessible on localhost:4000"
else
    echo "⚠️  LiteLLM not accessible - trying Tailscale..."
    if curl -s http://100.71.35.63:4000/v1/models > /dev/null 2>&1; then
        echo "✅ LiteLLM accessible via Tailscale (100.71.35.63:4000)"
    else
        echo "❌ LiteLLM not accessible"
        exit 1
    fi
fi

# Start Vertex Engine API if not running
if ! pgrep -f "uvicorn fastapi_app:app" > /dev/null 2>&1; then
    echo "Starting Vertex Engine API..."
    nohup python3 -m uvicorn fastapi_app:app --host 0.0.0.0 --port 8001 --reload > logs/vertex_engine.log 2>&1 &
    sleep 2
    
    if curl -s http://localhost:8001/health > /dev/null 2>&1; then
        echo "✅ Vertex Engine API started on port 8001"
    else
        echo "❌ Failed to start Vertex Engine API"
        exit 1
    fi
else
    echo "✅ Vertex Engine API already running"
fi

# Verify API health
HEALTH=$(curl -s http://localhost:8001/health)
echo "Health check: $HEALTH"

# Run database integrity check
echo "Running database integrity check..."
sqlite3 graph.db "PRAGMA integrity_check;"

echo "✅ Vertex Engine persistence check complete"
