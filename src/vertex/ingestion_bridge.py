"""Ingestion Bridge - Connect Vertex Engine with Ingestion Pipeline"""

import sys
from pathlib import Path
from typing import Dict, List, Optional

# Add workspace to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from vertex_engine.database import VertexDatabase
from vertex_engine.embedder import LiteLLMEmbedder
from vertex_engine.vertex_builder import VertexBuilder
from vertex_engine.cortex_linker import CortexLinker

from ingestion.cortex_connector import CortexIngestionConnector
from ingestion.unified_ingestion_pipeline import UnifiedIngestionPipeline, IngestionConfig


class VertexIngestionBridge:
    """Bridge between Ingestion Pipeline and Vertex Engine"""
    
    def __init__(self, vertex_db: VertexDatabase = None):
        self.vertex_db = vertex_db or VertexDatabase()
        self.embedder = LiteLLMEmbedder()
        self.vertex_builder = VertexBuilder(self.vertex_db, self.embedder)
        self.cortex_linker = CortexLinker(self.vertex_db)
        
        # Ingestion connector (Remote ChromaDB on Server A: 192.168.0.237)
        self.ingestion_connector = CortexIngestionConnector(
            chroma_host='192.168.0.237',
            chroma_port=8000,
            max_retries=3,
            retry_delay=2.0
        )
        
        # Ingestion config
        self.ingestion_config = IngestionConfig(
            clean_level='moderate',
            min_content_length=100,
            min_quality_score=60.0
        )
        
        self.ingestion_pipeline = UnifiedIngestionPipeline(config=self.ingestion_config)
    
    def index_ingestion_chunk(self, chunk: Dict[str, any], collection: str) -> Optional[Dict[str, any]]:
        """
        Index an ingestion chunk into Vertex Engine.
        
        Args:
            chunk: Chunk dict with 'content', 'metadata'
            collection: Source Cortex collection name
            
        Returns:
            Created vertex dict or None
        """
        return self.vertex_builder.index_cortex_document(
            doc={
                'content': chunk['content'],
                'metadata': chunk.get('metadata', {})
            },
            collection=collection
        )
    
    def sync_ingestion_collection_to_vertex(self, collection_name: str, 
                                           chunk_limit: int = None) -> List[Dict[str, any]]:
        """
        Sync all chunks from an ingestion collection to Vertex Engine.
        
        Args:
            collection_name: ChromaDB collection name (e.g., 'SCRAPED_WEB_UI_DATA')
            chunk_limit: Optional limit on number of chunks to process
            
        Returns:
            List of synced chunk info
        """
        synced = []
        
        try:
            # Get collection
            collection = self.ingestion_connector.chroma_client.get_collection(name=collection_name)
            
            # Get chunks
            result = collection.get(include=['documents', 'metadatas', 'embeddings'])
            
            print(f"🔍 Found {len(result['documents'])} chunks in {collection_name}")
            
            # Process each chunk
            for i, content in enumerate(result['documents'][:chunk_limit]):
                chunk = {
                    'content': content,
                    'metadata': result['metadatas'][i] if i < len(result['metadatas']) else {}
                }
                
                # Index into Vertex Engine
                vertex = self.index_ingestion_chunk(chunk, collection_name)
                
                if vertex:
                    # Get vertex id from the vertex dict
                    vertex_id = vertex.get('id') or vertex.get('vertex_id')
                    if vertex_id:
                        synced.append({
                            'chunk_id': result['ids'][i] if 'ids' in result else None,
                            'vertex_id': vertex_id,
                            'collection': collection_name
                        })
                    else:
                        print(f"⚠️ Vertex missing id field: {vertex}")
            
            print(f"✅ Synced {len(synced)} chunks from {collection_name} to Vertex Engine")
        
        except Exception as e:
            import traceback
            print(f"⚠️ Error syncing {collection_name}: {e}")
            print(f"Traceback: {traceback.format_exc()}")
        
        return synced
    
    def sync_all_ingestion_collections(self) -> Dict[str, List[Dict[str, any]]]:
        """
        Sync all ingestion collections to Vertex Engine.
        
        Returns:
            Dict mapping collection names to synced chunks
        """
        all_synced = {}
        
        # Get all ingestion collections
        ingestion_collections = [
            'SCRAPED_WEB_UI_DATA',
            'SCRAPED_BACKEND_DATA', 
            'SCRAPED_NEXTJS_DATA',
            'SCRAPED_ETHICAL_HACKING_DATA'
        ]
        
        for collection in ingestion_collections:
            synced = self.sync_ingestion_collection_to_vertex(collection)
            if synced:
                all_synced[collection] = synced
        
        return all_synced
    
    def hybrid_search_with_quality(self, query: str, k: int = 5) -> List[Dict[str, any]]:
        """
        Hybrid search with ingestion chunk quality metadata.
        
        Args:
            query: Search query
            k: Number of results
            
        Returns:
            Hybrid search results with quality scores
        """
        # Vertex Engine hybrid search
        vertex_results = self.cortex_linker.hybrid_search(query, k=k, search_type="both")
        
        # Add quality scores from ingestion metadata
        enhanced_results = []
        for result in vertex_results:
            if result.get('doc_id'):
                # Try to get chunk metadata from ingestion collection
                for collection in ['SCRAPED_WEB_UI_DATA', 'SCRAPED_BACKEND_DATA', 
                                  'SCRAPED_NEXTJS_DATA', 'SCRAPED_ETHICAL_HACKING_DATA']:
                    try:
                        coll = self.ingestion_connector.chroma_client.get_collection(name=collection)
                        chunk = coll.get(ids=[result['doc_id']], include=['metadatas'])
                        
                        if chunk and chunk.get('metadatas'):
                            result['quality_score'] = chunk['metadatas'][0].get('quality_score', 0)
                            result['chunk_source'] = collection
                            break
                    except:
                        pass
            
            enhanced_results.append(result)
        
        # Sort by quality score (if available)
        enhanced_results.sort(
            key=lambda x: x.get('quality_score', 0) * x.get('relevance', 0),
            reverse=True
        )
        
        return enhanced_results[:k]


if __name__ == "__main__":
    print("=== Vertex Ingestion Bridge Test ===\n")
    
    bridge = VertexIngestionBridge()
    
    # Test sync
    print("--- Syncing Ingestion Collections to Vertex Engine ---")
    synced = bridge.sync_all_ingestion_collections()
    
    for collection, items in synced.items():
        print(f"✅ {collection}: {len(items)} chunks indexed")
    
    # Test hybrid search
    print("\n--- Testing Hybrid Search with Quality Scores ---")
    results = bridge.hybrid_search_with_quality("Large Language Model", k=3)
    
    print(f"\n✅ Found {len(results)} results:")
    for i, r in enumerate(results, 1):
        print(f"   {i}. {r['source']}: {r.get('doc_id', r.get('vertex_id'))}")
        print(f"      Relevance: {r['relevance']:.2f}")
        if 'quality_score' in r:
            print(f"      Quality: {r['quality_score']:.2f}")
