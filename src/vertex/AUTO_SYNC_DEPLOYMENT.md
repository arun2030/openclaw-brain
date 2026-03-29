# Auto-Sync Trigger System Deployment

## Overview

The Auto-Sync Trigger synchronizes documents from the Ingestion Pipeline into the Vertex Engine graph every 5 minutes. Inside Docker the trigger runs automatically as part of the vertex container. This guide also covers manual/development deployment.

## System Components

| Component | File | Purpose |
|-----------|------|---------|
| Auto-Sync Trigger | `auto_sync_trigger.py` | Main sync orchestrator |
| Ingestion Bridge | `ingestion_bridge.py` | Ingestion → Vertex connection |

## Docker Deployment (Recommended)

The trigger is started automatically inside the `vertex` container. No extra setup is needed:

```bash
docker-compose up -d
docker-compose logs -f vertex
```

## Manual / Development Deployment

### 1. Set Up Environment

```bash
# From the src/vertex directory
cp .env.example .env
# Edit .env and fill in LITELLM_API_KEY, CHROMADB_HOST, etc.

python3 -m venv .venv
source .venv/bin/activate
pip install chromadb python-dotenv fastapi uvicorn psutil
```

### 2. Start the Trigger

```bash
# Run once
python3 auto_sync_trigger.py

# Run continuously
python3 auto_sync_trigger.py --continuous
```

## Configuration

All settings are controlled via environment variables (see `config.py`):

| Variable | Default | Description |
|----------|---------|-------------|
| `CHROMADB_HOST` | `chromadb` | ChromaDB service hostname |
| `CHROMADB_PORT` | `8000` | ChromaDB service port |
| `LITELLM_URL` | `http://localhost:4000` | LiteLLM proxy URL |
| `LITELLM_API_KEY` | *(required)* | LiteLLM API key — set in `.env` |
| `LITELLM_MODEL_EMBED` | `mxbai-embed-large:latest` | Embedding model |
| `VERTEX_API_PORT` | `8001` | Vertex Engine API port |

> Do not hardcode credentials or IP addresses in source files. Always use environment variables.

### Sync Parameters

Edit `auto_sync_trigger.py` to adjust sync behaviour:

```python
class AutoSyncConfig:
    SYNC_INTERVAL = 5          # minutes between syncs
    MAX_SYNC_AGE_MINUTES = 30  # force re-sync threshold
    MONITOR_COLLECTIONS = [
        'SCRAPED_WEB_UI_DATA',
        'SCRAPED_BACKEND_DATA',
        'SCRAPED_NEXTJS_DATA',
        'SCRAPED_ETHICAL_HACKING_DATA',
    ]
```

## Data Flow

```
Ingestion Pipeline (cleaning / dedup / chunking)
    ↓  JSONL documents
ChromaDB  ($CHROMADB_HOST:$CHROMADB_PORT)
    ↓  auto-sync every 5 min
Vertex Engine  (graph indexing + concept extraction)
```

## Health Monitoring

### Docker

```bash
# Container status
docker-compose ps

# Live logs
docker-compose logs -f vertex
```

### Log Files (manual deployment)

| File | Purpose |
|------|---------|
| `logs/sync_trigger_error.log` | Error output from the trigger |
| `sync_log.jsonl` | Per-sync event log |
| `sync_stats.json` | Running sync statistics |
| `last_sync.txt` | Timestamp of most recent sync |

Log paths resolve relative to `$OPENCLAW_HOME/workspace/vertex_engine/` (default: `/app/workspace/vertex_engine/`).

## Troubleshooting

**Trigger not syncing:**
1. Check ChromaDB is reachable: `curl http://$CHROMADB_HOST:$CHROMADB_PORT/api/v2/heartbeat`
2. Confirm `LITELLM_API_KEY` is set and valid
3. Review logs: `docker-compose logs vertex` or `logs/sync_trigger_error.log`

**Reset sync state:**
```bash
rm sync_stats.json last_sync.txt
```

## Updating the System

```bash
# Pull latest code
git pull

# Rebuild and restart containers (databases are preserved in named volumes)
docker-compose up -d --build --force-recreate
```

---

**Last Updated:** 2026-03-29
