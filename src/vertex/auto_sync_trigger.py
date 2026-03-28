#!/usr/bin/env python3
"""Auto-sync trigger - Sync ingestion collections to Vertex Engine"""

import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from vertex_engine.ingestion_bridge import VertexIngestionBridge


def get_scraped_collections() -> list:
    """Get all SCRAPED_* collections from ChromaDB"""
    bridge = VertexIngestionBridge()
    if bridge.ingestion_connector and bridge.ingestion_connector.chroma_client:
        collections = bridge.ingestion_connector.chroma_client.list_collections()
        return [c.name for c in collections if c.name.startswith('SCRAPED_')]
    else:
        print("❌ ChromaDB client not initialized")
        return []


def sync_all_collections():
    """Sync all SCRAPED collections to Vertex Engine"""
    bridge = VertexIngestionBridge()
    
    if not bridge.ingestion_connector or not bridge.ingestion_connector.chroma_client:
        print("❌ ChromaDB client not initialized - aborting sync")
        return 0
    
    collections = get_scraped_collections()
    print(f"Found {len(collections)} SCRAPED collections: {collections}")
    
    total_synced = 0
    for collection in collections:
        try:
            result = bridge.sync_ingestion_collection_to_vertex(collection)
            synced = len(result) if isinstance(result, list) else 0
            total_synced += synced
            print(f"  {collection}: {synced} chunks synced")
        except Exception as e:
            print(f"  {collection}: Error - {e}")
    
    return total_synced


if __name__ == "__main__":
    synced = sync_all_collections()
    print(f"\nTotal synced: {synced} chunks")
