# Vertex Engine - Core Components

This folder contains the Vertex Engine implementation — a graph-based reasoning layer that indexes documents from Cortex/ChromaDB and exposes REST API endpoints for traversal, reasoning, and hybrid search.

## Directory Structure

```
vertex/
├── schema.sql                    # SQLite database schema
├── config.py                     # Configuration (reads from env vars)
├── database.py                   # SQLite database connection and utilities
├── vertex_builder.py             # Parse Cortex docs → vertices + concepts
├── embedder.py                   # LiteLLM embedding generation
├── reasoning/                    # Reasoning engine
│   ├── __init__.py
│   ├── deductive.py              # Top-down: premises → conclusions
│   ├── inductive.py              # Bottom-up: examples → generalizations
│   └── abductive.py              # Best-explanation: observations → causes
├── indexer.py                    # Full indexing pipeline
├── fastapi_app.py                # REST API server
├── cortex_linker.py              # Sync Cortex/ChromaDB documents → vertices
├── ingestion_bridge.py           # Ingestion Pipeline → Vertex Engine bridge
├── auto_sync_trigger.py          # Auto-sync trigger (every 5 min)
├── INGESTION_INTEGRATION.md      # Ingestion bridge documentation
└── AUTO_SYNC_DEPLOYMENT.md       # Auto-sync deployment guide
```

## Dependencies

```bash
pip install fastapi uvicorn requests python-dotenv chromadb psutil
```

> `sqlite3` is part of the Python standard library and does not need to be installed separately.

## Quick Start (Docker)

The Vertex Engine runs as a container inside the `openclaw_mesh` network. Use Docker Compose from the repository root:

```bash
docker-compose up -d vertex
```

The API will be available at `http://localhost:8001`.

### Manual Start (Development)

```bash
# Copy and fill in environment variables
cp .env.example .env

# Initialize database
sqlite3 graph.db < schema.sql

# Start API server
uvicorn fastapi_app:app --host 0.0.0.0 --port 8001 --reload
```

## Environment Variables

All configuration is read from environment variables. Copy `.env.example` to `.env` and fill in your values:

```bash
# LiteLLM / Embedding
LITELLM_URL=http://localhost:4000
LITELLM_API_KEY=<your-key>
LITELLM_MODEL_EMBED=mxbai-embed-large:latest
LITELLM_MODEL_REASON=qwen3.5:latest

# ChromaDB (use Docker service name inside mesh, or localhost for manual dev)
CHROMADB_HOST=chromadb
CHROMADB_PORT=8000

# Vertex Engine API
VERTEX_API_HOST=0.0.0.0
VERTEX_API_PORT=8001
```

> Never commit `.env` or any file containing real API keys. The `.gitignore` is pre-configured to exclude `.env` and `*.db` files.

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check — returns vertex/edge/concept counts |
| `/vertices` | GET | List vertices (params: `vertex_type`, `limit` 1–1000) |
| `/vertices` | POST | Create a new vertex |
| `/vertices/{id}` | GET | Get vertex by ID |
| `/vertices/{id}/edges` | GET | Get all edges for a vertex |
| `/vertices/{id}/neighbors` | GET | Get neighboring vertices |
| `/edges` | GET | List edges (param: `edge_type`) |
| `/edges` | POST | Create a new edge |
| `/traverse` | POST | Graph traversal (depth 1–10) |
| `/reason` | POST | Generate reasoning chain (deductive / inductive / abductive) |
| `/hybrid-search` | POST | Combined vector + graph search (k 1–100) |
| `/sync-cortex` | POST | Sync a ChromaDB collection into the vertex graph |

### Example Requests

```bash
# Health check
curl http://localhost:8001/health

# List vertices
curl "http://localhost:8001/vertices?limit=20"

# Graph traversal (depth capped at 10)
curl -X POST http://localhost:8001/traverse \
  -H "Content-Type: application/json" \
  -d '{"start_vertex": "<id>", "depth": 3}'

# Hybrid search
curl -X POST http://localhost:8001/hybrid-search \
  -H "Content-Type: application/json" \
  -d '{"query": "LLM fine-tuning", "k": 5, "search_type": "both"}'
```

## Auto-Sync System

The auto-sync trigger polls ChromaDB every 5 minutes and indexes new documents into the vertex graph.

| Component | Purpose |
|-----------|---------|
| `ingestion_bridge.py` | Connects Ingestion Pipeline → Vertex Engine |
| `auto_sync_trigger.py` | Runs the sync loop (every 5 min) |

Inside Docker the trigger runs as part of the vertex container. See [AUTO_SYNC_DEPLOYMENT.md](./AUTO_SYNC_DEPLOYMENT.md) for details.

### Data Flow

```
Ingestion Pipeline (cleaning / dedup / chunking)
    ↓
ChromaDB  (CHROMADB_HOST:CHROMADB_PORT)
    ↓  auto-sync every 5 min
Vertex Engine  (graph indexing + concept extraction)
```
