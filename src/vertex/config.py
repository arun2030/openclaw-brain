# Vertex Engine Configuration

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "graph.db"
LOGS_DIR = BASE_DIR / "logs"

# Ensure directories exist
LOGS_DIR.mkdir(exist_ok=True)

# LiteLLM Configuration
LITELLM_URL = os.getenv("LITELLM_URL", "http://localhost:4000")
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY", "sk-1d9d8aae220070ba81bbb4a2ad837b67")
LITELLM_MODEL_EMBED = os.getenv("LITELLM_MODEL_EMBED", "mxbai-embed-large:latest")
LITELLM_MODEL_REASON = os.getenv("LITELLM_MODEL_REASON", "qwen3.5:latest")

# ChromaDB Configuration
CHROMADB_HOST = os.getenv("CHROMADB_HOST", "localhost")
CHROMADB_PORT = int(os.getenv("CHROMADB_PORT", "8000"))

# Vertex Engine Configuration
API_HOST = os.getenv("VERTEX_API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("VERTEX_API_PORT", "8001"))

# Embedding Configuration
EMBEDDING_DIMS = 1024
MAX_INPUT_LENGTH = 500

# Graph Configuration
MAX_HOPS = 5
MIN_CONFIDENCE = 0.5
