# Auto-Sync Trigger System Deployment

## Overview

The Auto-Sync Trigger system provides automatic synchronization from Ingestion Pipeline to Vertex Engine every 5 minutes. This deployment guide covers installation, configuration, and maintenance.

## System Components

| Component | File | Purpose |
|-----------|------|---------|
| Auto-Sync Trigger | `auto_sync_trigger.py` | Main sync orchestrator |
| Ingestion Bridge | `ingestion_bridge.py` | Ingestion → Vertex connection |
| Health Check | `health_check_auto_sync.sh` | Monitor sync status |
| Auto-Heal | `autoheal_auto_sync.sh` | Auto-recovery on failure |
| LaunchAgent | `com.openclaw.vertex-engine-sync.plist` | Persistent auto-start |
| Setup Script | `setup_vertex_sync_launchagent.sh` | Deployment automation |

## Quick Start

```bash
# Run setup script (installs dependencies, creates LaunchAgent, starts service)
cd /Users/arun/.openclaw/workspace/vertex_engine
bash setup_vertex_sync_launchagent.sh

# Verify installation
./health_check_auto_sync.sh
```

## Manual Installation

If you prefer manual setup:

### 1. Create Virtual Environment

```bash
cd /Users/arun/.openclaw/workspace/vertex_engine
python3 -m venv venvs/vertex_engine
source venvs/vertex_engine/bin/activate
pip install chromadb python-dotenv fastapi uvicorn
```

### 2. Install LaunchAgent

```bash
cp com.openclaw.vertex-engine-sync.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.openclaw.vertex-engine-sync.plist
```

### 3. Start Service

```bash
# Manual start (for testing)
python3 auto_sync_trigger.py --continuous

# Or start via LaunchAgent
launchctl kickstart "gui/501/com.openclaw.vertex-engine-sync"
```

## Configuration

### Environment Variables

No external environment variables required. The system uses:
- Gateway ChromaDB: `192.168.0.237:8000`
- Vertex Engine: `localhost:8001`
- Local workspace: `/Users/arun/.openclaw/workspace/vertex_engine`

### Sync Parameters

Edit `auto_sync_trigger.py`:

```python
class AutoSyncConfig:
    SYNC_INTERVAL = 5  # minutes
    MAX_SYNC_AGE_MINUTES = 30  # force sync threshold
    MONITOR_COLLECTIONS = [
        'SCRAPED_WEB_UI_DATA',
        'SCRAPED_BACKEND_DATA',
        'SCRAPED_NEXTJS_DATA',
        'SCRAPED_ETHICAL_HACKING_DATA'
    ]
```

## Data Flow

```
Server A Scrapers (79.99.44.147)
    ↓ (JSONL files)
Server A Ingestion Pipeline
    ↓ (cleaned, deduped, chunked)
Gateway ChromaDB (192.168.0.237:8000)
    ↓ (4 collections, 271 chunks)
Auto-Sync Trigger (every 5 min)
    ↓
Vertex Engine (graph indexing)
```

## Health Monitoring

### Command Line

```bash
./health_check_auto_sync.sh
```

### Output Example

```
=== Vertex Engine Auto-Sync Health Check ===
✅ Auto-Sync Trigger: Running (PID: 88699)
✅ Last Sync: Within the last hour (180 seconds ago)
✅ Total Chunks Indexed: 271
✅ Sync Log Entries: 15
✅ LaunchAgent: Configured
✅ LaunchAgent: Active
```

### Log Files

- **Sync Log:** `/Users/arun/.openclaw/workspace/vertex_engine/sync_log.jsonl`
- **Stats:** `/Users/arun/.openclaw/workspace/vertex_engine/sync_stats.json`
- **Last Sync:** `/Users/arun/.openclaw/workspace/vertex_engine/last_sync.txt`
- **Error Log:** `/Users/arun/.openclaw/workspace/vertex_engine/logs/sync_trigger_error.log`

## Auto-Healing

### Manual Recovery

```bash
cd /Users/arun/.openclaw/workspace/vertex_engine
bash autoheal_auto_sync.sh
```

### Automatic Recovery

The LaunchAgent includes `KeepAlive: true` to automatically restart the trigger if it crashes.

### Troubleshooting

1. **Trigger not running:**
   ```bash
   launchctl kickstart "gui/501/com.openclaw.vertex-engine-sync"
   ```

2. **Check logs:**
   ```bash
   tail -f /Users/arun/.openclaw/workspace/vertex_engine/logs/sync_trigger_error.log
   ```

3. **Reset sync state:**
   ```bash
   rm /Users/arun/.openclaw/workspace/vertex_engine/sync_stats.json
   rm /Users/arun/.openclaw/workspace/vertex_engine/last_sync.txt
   ```

## Persistence

### LaunchAgent Configuration

```xml
<key>StartInterval</key>
<integer>300</integer>  <!-- Every 5 minutes -->

<key>RunAtLoad</key>
<true/>

<key>KeepAlive</key>
<true/>  <!-- Auto-restart on crash -->
```

### Verification

```bash
# Check LaunchAgent is loaded
launchctl list | grep vertex-engine

# Check persistence
launchctl print gui/501/com.openclaw.vertex-engine-sync
```

## Integration with Health Checks

The system is integrated into:

- **ENHANCED_COMPREHENSIVE_HEALTH_CHECK.sh** - Main health check every 4 hours
- **unified_autoheal.sh** - Auto-heal every 2 hours

### Health Check Status

```
=== VERTEX ENGINE AUTO-SYNC TRIGGER ===
✅ Auto-Sync Trigger: RUNNING (PID: PID)
✅ Last Sync: [timestamp] ([seconds] seconds ago)
✅ Total Chunks Indexed: [count]
✅ Sync Log Entries: [count]
✅ LaunchAgent: Configured
✅ LaunchAgent: Active
```

## Updating the System

```bash
cd /Users/arun/.openclaw/workspace/vertex_engine

# Stop service
launchctl unload ~/Library/LaunchAgents/com.openclaw.vertex-engine-sync.plist

# Update code (git pull or copy new files)
# ... update files ...

# Restart service
launchctl load ~/Library/LaunchAgents/com.openclaw.vertex-engine-sync.plist
```

## Uninstall

```bash
# Stop service
launchctl unload ~/Library/LaunchAgents/com.openclaw.vertex-engine-sync.plist

# Remove LaunchAgent
rm ~/Library/LaunchAgents/com.openclaw.vertex-engine-sync.plist

# Remove venv (optional)
rm -rf /Users/arun/.openclaw/workspace/vertex_engine/venvs/vertex_engine
```

## Support

For issues or questions:
1. Check logs: `logs/sync_trigger_error.log`
2. Run health check: `health_check_auto_sync.sh`
3. Review documentation: `README.md`, `INGESTION_INTEGRATION.md`

---

**Last Updated:** Sun Mar 8 12:51 GMT 2026
