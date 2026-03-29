"""Cortex Linker - Integrate Vertex Engine with Cortex Engine (ChromaDB)"""

from typing import List, Dict, Optional
import hashlib
from database import VertexDatabase
from vertex_builder import VertexBuilder
from config import CHROMADB_HOST, CHROMADB_PORT


class CortexLinker:
    """Bridge between Cortex Engine and Vertex Engine"""
    
    def __init__(self, db: VertexDatabase = None):
        self.db = db or VertexDatabase()
        self.builder = VertexBuilder(db)
    
    def sync_cortex_to_vertex(self, collection_name: str) -> List[Dict]:
        """
        Sync Cortex documents to Vertex Engine.
        
        Args:
            collection_name: ChromaDB collection name
            
        Returns:
            List of synced document IDs
        """
        
        synced = []
        
        # Get collection from ChromaDB
        try:
            import chromadb
            client = chromadb.HttpClient(host=CHROMADB_HOST, port=CHROMADB_PORT)
            collection = client.get_collection(name=collection_name)
            
            # Get all documents from collection
            docs = collection.get(include=['documents', 'metadatas'])
            
            print(f"🔍 Found {len(docs['documents'])} documents in {collection_name}")
            
            for i, content in enumerate(docs['documents']):
                doc = {
                    'content': content,
                    'metadata': docs['metadatas'][i] if i < len(docs['metadatas']) else {}
                }
                
                # Generate a ref ID
                doc_id = hashlib.sha256(content.encode()).hexdigest()
                
                vertex = self.builder.index_cortex_document(
                    doc,
                    collection_name
                )
                
                if vertex:
                    synced.append({
                        'doc_id': doc_id,
                        'vertex_id': vertex['id'],
                        'collection': collection_name
                    })
            
            print(f"✅ Synced {len(synced)} documents from {collection_name}")
            
        except Exception as e:
            print(f"⚠️ Error syncing Cortex collection {collection_name}: {e}")
        
        return synced
    
    def hybrid_search(self, query: str, k: int = 5, search_type: str = "both") -> List[Dict]:
        """
        Combine vector search (Cortex) with graph search (Vertex).
        
        Args:
            query: Search query
            k: Number of results to return
            search_type: "vector", "graph", or "both"
            
        Returns:
            Combined and reranked results
        """
        
        results = []
        
        if search_type in ["vector", "both"]:
            # Vector search via Cortex
            try:
                import chromadb
                client = chromadb.HttpClient(host=CHROMADB_HOST, port=CHROMADB_PORT)
                
                # Search across all collections
                all_collections = client.list_collections()
                
                for collection in all_collections:
                    if collection.name.startswith("vertex"):
                        continue  # Skip vertex engine collections
                    
                    try:
                        collection_results = collection.query(
                            query_texts=[query],
                            n_results=k
                        )
                        
                        for doc_id, distance in zip(
                            collection_results['ids'][0],
                            collection_results['distances'][0]
                        ):
                            # Calculate relevance score (lower distance = higher relevance)
                            relevance = 1 - min(distance, 1.0)
                            
                            results.append({
                                'source': 'vector',
                                'collection': collection.name,
                                'doc_id': doc_id,
                                'relevance': relevance
                            })
                    except:
                        # Collection may not support query
                        pass
                        
            except Exception as e:
                print(f"⚠️ Vector search failed: {e}")
        
        if search_type in ["graph", "both"]:
            # Graph search via Vertex Engine
            # Find concept vertices that match query
            concepts = self.db.execute_query(
                "SELECT * FROM vertices WHERE type = 'concept' AND content LIKE ?",
                (f"%{query}%",)
            )
            
            for concept in concepts[:k]:
                # Find connected documents
                connected = self.db.get_connected_vertices(concept['id'])
                
                for doc in connected[:k]:
                    results.append({
                        'source': 'graph',
                        'concept': concept['content'],
                        'doc_id': doc['id'],
                        'relevance': 0.8
                    })
        
        # Rerank results
        results.sort(key=lambda x: x['relevance'], reverse=True)
        
        # Deduplicate and limit
        seen = set()
        unique_results = []
        for r in results:
            key = r.get('doc_id') or r.get('vertex_id')
            if key not in seen:
                seen.add(key)
                unique_results.append(r)
        
        return unique_results[:k]


if __name__ == "__main__":
    print("=== Cortex Linker Test ===")
    
    linker = CortexLinker()
    
    # Test hybrid search
    print("\n--- Testing Hybrid Search ---")
    results = linker.hybrid_search("Large Language Model", k=3, search_type="both")
    
    print(f"\n✅ Found {len(results)} results:")
    for i, r in enumerate(results, 1):
        print(f"   {i}. {r['source']}: {r.get('doc_id', r.get('vertex_id'))} (relevance: {r['relevance']:.2f})")
        if 'concept' in r:
            print(f"      Concept: {r['concept']}")
