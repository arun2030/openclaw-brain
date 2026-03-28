#!/bin/bash
# Auto-sync cron job - Sync ingestion collections to Vertex Engine
# Runs every 5 minutes via OpenClaw cron

cd /Users/arun/.openclaw/workspace
source ~/.openclaw/venvs/openclaw_310/bin/activate
python3 vertex_engine/auto_sync_trigger.py