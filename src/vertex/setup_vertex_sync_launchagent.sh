#!/bin/bash
#
# Setup Vertex Engine Auto-Sync LaunchAgent
# ==========================================
# Creates and loads LaunchAgent for automatic ingestion sync
#

LAUNCHAGENTS_DIR="$HOME/Library/LaunchAgents"
WORKSPACE_DIR="/Users/arun/.openclaw/workspace"
VERTEX_DIR="$WORKSPACE_DIR/vertex_engine"
LAUNCHAGENT_FILE="$LAUNCHAGENTS_DIR/com.openclaw.vertex-engine-sync.plist"

echo "=== Vertex Engine Auto-Sync LaunchAgent Setup ==="

# Create LaunchAgents directory if needed
mkdir -p "$LAUNCHAGENTS_DIR"
mkdir -p "$VERTEX_DIR/logs"

# Create virtual environment for Vertex Engine
if [ ! -d "$VERTEX_DIR/venvs/vertex_engine" ]; then
    echo "Creating virtual environment..."
    python3 -m venv "$VERTEX_DIR/venvs/vertex_engine"
fi

# Install required dependencies
echo "Installing dependencies..."
"$VERTEX_DIR/venvs/vertex_engine/bin/pip3" install chromadb python-dotenv fastapi uvicorn 2>/dev/null

# Check if launchagent already exists
if [ -f "$LAUNCHAGENT_FILE" ]; then
    echo "⚠️  LaunchAgent already exists at $LAUNCHAGENT_FILE"
    echo "   Unloading existing LaunchAgent..."
    launchctl unload "$LAUNCHAGENT_FILE" 2>/dev/null || true
fi

# Copy launchagent file
echo "Copying LaunchAgent..."
cp "$VERTEX_DIR/com.openclaw.vertex-engine-sync.plist" "$LAUNCHAGENT_FILE"

# Validate XML syntax
echo "Validating XML syntax..."
if plutil -lint "$LAUNCHAGENT_FILE" >/dev/null 2>&1; then
    echo "✅ LaunchAgent XML syntax valid"
else
    echo "❌ LaunchAgent XML syntax invalid"
    exit 1
fi

# Load LaunchAgent
echo "Loading LaunchAgent..."
launchctl load "$LAUNCHAGENT_FILE"

if [ $? -eq 0 ]; then
    echo "✅ LaunchAgent loaded successfully"
    echo "✅ Auto-Sync Trigger will run every 5 minutes"
else
    echo "❌ Failed to load LaunchAgent"
    exit 1
fi

# Verify launchagent is running
echo ""
echo "=== Verification ==="
if pgrep -f "auto_sync_trigger.py" >/dev/null; then
    echo "✅ Auto-Sync Trigger is running"
    SYNC_PID=$(pgrep -f "auto_sync_trigger.py" | head -1)
    echo "   PID: $SYNC_PID"
else
    echo "⚠️  Auto-Sync Trigger may not be running yet"
fi

echo ""
echo "=== Setup Complete ==="
echo "To check sync status, run:"
echo "  /Users/arun/.openclaw/workspace/vertex_engine/health_check_auto_sync.sh"
echo ""
echo "To stop the service, run:"
echo "  launchctl unload $LAUNCHAGENT_FILE"
