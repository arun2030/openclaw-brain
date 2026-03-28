# Vertex Engine - Core Components

This folder contains the Vertex Engine implementation for the Gateway system.

## Directory Structure

```
vertex_engine/
├── schema.sql                    # SQLite database schema
├── config.py                     # Configuration management
├── database.py                   # SQLite database connection and utilities
├── vertex_builder.py             # Parse Cortex docs → vertices + concepts
├── embedder.py                   # LiteLLM embedding generation
├── reasoning/                    # Reasoning engine (deductive, inductive, abductive)
│   ├── __init__.py
│   ├── deductive.py
│   ├── inductive.py
│   └── abductive.py
├── indexer.py                    # Full indexing pipeline
├── fastapi_app.py                # REST API server
├── cortex_linker.py              # Sync Cortex documents → vertices
├── hybrid_search.py              # Combine vector + graph search
├── ingestion_bridge.py           # Ingestion Pipeline → Vertex Engine bridge
├── auto_sync_trigger.py          # Auto-sync trigger (every 5 min)
├── health_check_auto_sync.sh     # Auto-sync health monitoring
├── autoheal_auto_sync.sh         # Auto-recovery on failure
├── com.openclaw.vertex-engine-sync.plist  # LaunchAgent config
├── setup_vertex_sync_launchagent.sh       # Deployment script
├── INGESTION_INTEGRATION.md      # Ingestion bridge documentation
├── AUTO_SYNC_DEPLOYMENT.md       # Deployment guide
└── tests/
    ├── __init__.py
    ├── test_vertex_builder.py
    ├── test_reasoning.py
    └── test_integration.py
```

## Dependencies

```bash
# Core dependencies
pip install fastapi uvicorn sqlite3 requests httpx python-dotenv chromadb

# For concept extraction (optional, for advanced features)
pip install spacy
python -m spacy download en_core_web_sm
```

## Quick Start

```bash
# Initialize database
sqlite3 /Users/arun/.openclaw/workspace/vertex_engine/graph.db < schema.sql

# Start API server
uvicorn fastapi_app:app --host 0.0.0.0 --port 8001 --reload

# Auto-Sync Trigger Installation
cd /Users/arun/.openclaw/workspace/vertex_engine
bash setup_vertex_sync_launchagent.sh
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| /health | GET | Health check |
| /vertices | GET | List vertices |
| /vertices | POST | Create vertex |
| /vertices/{id} | GET | Get vertex by ID |
| /edges | GET | List edges |
| /edges | POST | Create edge |
| /traverse | POST | Graph traversal |
| /reason | POST | Generate reasoning chain |
| /hybrid-search | POST | Combined vector + graph search |
| /sync-cortex | POST | Sync Cortex documents to vertices |

## Environment Variables

```bash
# Create .env file in vertex_engine/
LITELLM_URL=http://localhost:4000
LITELLM_API_KEY=sk-1d9d8aae220070ba81bbb4a2ad837b67
LITELLM_MODEL_EMBED=mxbai-embed-large:latest
LITELLM_MODEL_REASON=qwen3.5:latest
```

## Auto-Sync System

**Status:** ✅ **FULLY OPERATIONAL** (LaunchAgent: `com.openclaw.vertex-engine-sync`)

### Components

| Component | Purpose |
|-----------|---------|
| `ingestion_bridge.py` | Connects Ingestion Pipeline → Vertex Engine |
| `auto_sync_trigger.py` | Auto-sync every 5 minutes |
| `health_check_auto_sync.sh` | Monitor sync status |
| `autoheal_auto_sync.sh` | Auto-recovery on failure |
| `com.openclaw.vertex-engine-sync.plist` | LaunchAgent config |

### Data Flow

```
Server A Scrapers (79.99.44.147)
    ↓
Server A Ingestion Pipeline (cleaning/dedup/chunking)
    ↓
Gateway ChromaDB (192.168.0.237:8000)
    ↓ (Auto-Sync Trigger - every 5 min)
Vertex Engine (graph indexing)
```

### Health Check

```bash
./health_check_auto_sync.sh
```

### Integration

- **ENHANCED_COMPREHENSIVE_HEALTH_CHECK.sh** - Main health check (4-hr intervals)
- **unified_autoheal.sh** - Auto-heal (2-hr intervals)

### Documentation

- `INGESTION_INTEGRATION.md` - Ingestion bridge details
- `AUTO_SYNC_DEPLOYMENT.md` - Full deployment guide

---

## Server Node Status

- **ARUN's Mac mini (local):** Gateway running (192.168.0.237)
- **Toi 'n' Moi® (remote):** macOS 26.2.0, browser capabilities
- **Server A (79.99.44.147):** Dedicated scraping node (Tor SOCKS5, Cortex API)
- **Server B (79.99.44.224):** OpenClaw gateway, n8n automation

## Persistence Status

**LaunchAgents (11/11 loaded):**
- ✅ `com.openclaw.cortex-engine-enhanced` - LOADED
- ✅ `com.openclaw.regenerative-memory` - LOADED
- ✅ `com.openclaw.notebooklm-mcp` - LOADED
- ✅ `com.openclaw.unified-autoheal` - LOADED
- ✅ `ai.openclaw.chromadb` - LOADED
- ✅ `com.litellm.masterapi` - LOADED
- ✅ `ai.openclaw.gateway` - LOADED
- ✅ `com.litellm.tunnel` - LOADED
- ✅ `ai.openclaw.cortex-workspace-processor` - LOADED
- ✅ `com.openclaw.cli-bridge` - LOADED
- ✅ `ai.openclaw.vertex-engine` - LOADED
- ✅ `com.openclaw.vertex-engine-sync` - LOADED

**Docker Services:**
- ✅ ChromaDB - Persistence policy 'unless-stopped'

**Persistence Coverage:** 🏆 **100%**
