# Vertex Engine – Ingestion Pipeline Integration

## Overview

The Ingestion Pipeline and Vertex Engine are integrated via `ingestion_bridge.py`. This bridge:

- Reads cleaned, deduplicated, chunked documents from ChromaDB
- Indexes them into the Vertex Engine graph with concept extraction
- Exposes hybrid search combining vector similarity with graph relationships

## Integration File

**Location:** `src/vertex/ingestion_bridge.py`

**Key Components:**

| Class / Method | Description |
|----------------|-------------|
| `VertexIngestionBridge` | Main integration class |
| `index_ingestion_chunk()` | Index a single chunk into Vertex Engine |
| `sync_ingestion_collection_to_vertex()` | Sync one ChromaDB collection |
| `sync_all_ingestion_collections()` | Sync all configured collections |
| `hybrid_search_with_quality()` | Hybrid search weighted by quality score |

## Quick Start

```python
from vertex_engine.ingestion_bridge import VertexIngestionBridge

bridge = VertexIngestionBridge()

# Sync all ingestion collections to Vertex Engine
synced = bridge.sync_all_ingestion_collections()
# Returns: {'SCRAPED_WEB_UI_DATA': [...], ...}

# Hybrid search with quality scores
results = bridge.hybrid_search_with_quality("LLM fine-tuning", k=3)
# Returns results sorted by (quality_score × relevance)
```

## Configuration

ChromaDB connection is read from environment variables (defined in `config.py`):

```bash
CHROMADB_HOST=chromadb   # Docker service name, or hostname/IP for manual deploy
CHROMADB_PORT=8000
```

Do not hardcode hostnames or IP addresses in source files.

## Data Flow

```
Ingestion Pipeline (cleaning / dedup / chunking)
    ↓
ChromaDB ($CHROMADB_HOST:$CHROMADB_PORT)
    ↓
VertexIngestionBridge
    ↓
Vertex Engine (graph indexing + concept extraction)
```

## Integration Collections

| Ingestion Collection | Description |
|---------------------|-------------|
| `SCRAPED_WEB_UI_DATA` | Web UI development content |
| `SCRAPED_BACKEND_DATA` | Backend development content |
| `SCRAPED_NEXTJS_DATA` | Next.js framework content |
| `SCRAPED_ETHICAL_HACKING_DATA` | Security / ethical hacking content |

## Benefits

1. **Quality Filtering** — Ingestion pipeline quality scores are preserved in Vertex search results
2. **Graph Relationships** — Concepts extracted and connected to source documents
3. **Hybrid Search** — Combines vector similarity (ChromaDB) with graph traversal (Vertex)
4. **Shared Embeddings** — Reuses the same `mxbai-embed-large` embedding model

## Adding API Endpoints

To expose the bridge via the Vertex Engine REST API, add to `fastapi_app.py`:

```python
from pydantic import Field

@app.post("/ingestion/sync")
async def sync_ingestion(collection: str = None):
    bridge = VertexIngestionBridge()
    if collection:
        synced = bridge.sync_ingestion_collection_to_vertex(collection)
    else:
        synced = bridge.sync_all_ingestion_collections()
    return {"synced": synced}


@app.post("/ingestion/hybrid-search")
async def hybrid_search_with_quality(query: str, k: int = Field(5, ge=1, le=100)):
    bridge = VertexIngestionBridge()
    results = bridge.hybrid_search_with_quality(query, k)
    return {"results": results}
```

## Running Manually

```bash
# Test a single sync run
python src/vertex/ingestion_bridge.py

# Or via Docker
docker-compose exec vertex python ingestion_bridge.py
```

Periodic sync is handled automatically by `auto_sync_trigger.py`. See [AUTO_SYNC_DEPLOYMENT.md](./AUTO_SYNC_DEPLOYMENT.md).
