"""Full Indexing Pipeline - Connect all Vertex Engine components"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from database import VertexDatabase
from embedder import LiteLLMEmbedder
from vertex_builder import VertexBuilder
from cortex_linker import CortexLinker


class FullIndexer:
    """Full pipeline for indexing Cortex documents into Vertex Engine"""
    
    def __init__(self):
        self.db = VertexDatabase()
        self.embedder = LiteLLMEmbedder()
        self.builder = VertexBuilder(self.db, self.embedder)
        self.linker = CortexLinker(self.db)
    
    def index_document(self, content: str, title: str = None, 
                       metadata: dict = None, collection: str = None) -> dict:
        """
        Index a single document through full pipeline.
        
        1. Generate embedding
        2. Create vertex
        3. Extract concepts
        4. Connect concepts
        
        Returns:
            Created vertex dict
        """
        
        return self.builder.index_cortex_document(
            {'content': content, 'title': title, 'metadata': metadata or {}},
            collection or "vertex_engine"
        )
    
    def sync_collection(self, collection_name: str) -> list:
        """
        Sync entire Cortex collection to Vertex Engine.
        
        Args:
            collection_name: ChromaDB collection name
            
        Returns:
            List of synced document info
        """
        
        return self.linker.sync_cortex_to_vertex(collection_name)
    
    def get_stats(self) -> dict:
        """Get system statistics"""
        
        return {
            'vertices': self.db.get_vertex_count(),
            'edges': self.db.get_edge_count(),
            'concepts': self.db.get_concept_count(),
            'collections_synced': self._get_synced_collections()
        }
    
    def _get_synced_collections(self) -> list:
        """Get list of synced Cortex collections"""
        collections = self.db.execute_query(
            "SELECT DISTINCT cortex_collection FROM vertices WHERE cortex_collection IS NOT NULL"
        )
        return [c['cortex_collection'] for c in collections if c['cortex_collection']]


if __name__ == "__main__":
    print("=== Vertex Engine Full Indexer Test ===")
    
    indexer = FullIndexer()
    
    # Test indexing a document
    print("\n--- Testing Document Indexing ---")
    
    test_doc = """A Large Language Model (LLM) is a type of artificial intelligence model 
    that is trained on vast amounts of text data. LLMs can generate human-like text, 
    answer questions, and perform various natural language processing tasks. They work 
    by predicting the next word in a sequence based on the context provided by previous words.
    """
    
    vertex = indexer.index_document(
        content=test_doc,
        title="Large Language Model Overview",
        metadata={'category': 'AI', 'source': 'test'},
        collection='llm_test'
    )
    
    if vertex:
        print(f"✅ Indexed vertex: {vertex['id']}")
        print(f"   Type: {vertex['type']}")
        print(f"   Title: {vertex['title']}")
        
        # Check concepts
        concepts = indexer.db.get_concept(vertex['id'][:16])
        if concepts:
            print(f"   Concepts: {concepts['name']}")
    
    # Test collection sync (if Cortex collection exists)
    print("\n--- Testing Collection Sync ---")
    synced = indexer.sync_collection('LLM_CREATION')
    
    if synced:
        print(f"✅ Synced {len(synced)} documents from LLM_CREATION")
    
    # Test stats
    print("\n--- System Statistics ---")
    stats = indexer.get_stats()
    
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Test hybrid search
    print("\n--- Testing Hybrid Search ---")
    results = indexer.linker.hybrid_search("Large Language Model", k=3, search_type="both")
    
    print(f"✅ Found {len(results)} hybrid search results:")
    for i, r in enumerate(results, 1):
        print(f"   {i}. {r['source']}: {r.get('doc_id', r.get('vertex_id', 'N/A'))} (relevance: {r['relevance']:.2f})")
