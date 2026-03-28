"""Test Vertex Engine integration with existing Cortex system"""

import sys
import json
from pathlib import Path

# Add vertex_engine to path
sys.path.insert(0, str(Path(__file__).parent))

from indexer import FullIndexer
from database import VertexDatabase


class CortexIntegrationTest:
    """Test integration with existing Cortex system"""
    
    def __init__(self):
        self.indexer = FullIndexer()
        self.db = VertexDatabase()
    
    def test_llm_slm_documents(self):
        """Test indexing LLM/SLM documents from existing collections"""
        
        print("\n=== Testing LLM/SLM Document Indexing ===")
        
        # Test with LLM_CREATION collection
        print("\n--- Testing LLM_CREATION collection ---")
        
        # First check if collection exists
        try:
            import chromadb
            client = chromadb.HttpClient(host='192.168.0.237', port=8000)
            collections = client.list_collections()
            
            llm_collections = [c for c in collections if c.name in ['LLM_CREATION', 'SLM_CREATION']]
            print(f"Found collections: {[c.name for c in llm_collections]}")
            
            if llm_collections:
                for collection in llm_collections:
                    print(f"\nTesting {collection.name}...")
                    
                    # Get all documents
                    docs = collection.get(include=['documents', 'metadatas'])
                    
                    if docs['documents']:
                        print(f"Found {len(docs['documents'])} documents")
                        
                        # Test indexing first document
                        test_doc = {
                            'content': docs['documents'][0],
                            'metadata': docs['metadatas'][0] if len(docs['metadatas']) > 0 else {}
                        }
                        
                        print(f"Testing document: {test_doc['content'][:80]}...")
                        
                        vertex = self.indexer.index_document(
                            content=test_doc['content'],
                            title=test_doc.get('metadata', {}).get('title', None),
                            metadata=test_doc.get('metadata', {}),
                            collection=collection.name
                        )
                        
                        if vertex:
                            print(f"✅ Successfully created vertex: {vertex['id']}")
                            print(f"   Type: {vertex['type']}")
                            print(f"   Title: {vertex['title']}")
                            
                            # Check concepts
                            concepts = self.db.get_concept(vertex['id'][:16])
                            if concepts:
                                print(f"   Concepts: {concepts['name']}")
                            else:
                                print("   No concepts extracted")
                        else:
                            print("❌ Failed to create vertex")
                    else:
                        print("No documents found in collection")
            else:
                print("No LLM/SLM collections found")
        
        except Exception as e:
            print(f"⚠️ Error testing collections: {e}")
    
    def test_hybrid_search(self):
        """Test hybrid search across both systems"""
        
        print("\n=== Testing Hybrid Search ===")
        
        try:
            query = "Large Language Model"
            results = self.indexer.linker.hybrid_search(query, k=3, search_type="both")
            
            print(f"\n✅ Found {len(results)} hybrid search results:")
            for i, r in enumerate(results, 1):
                print(f"   {i}. {r['source']}: {r.get('doc_id', r.get('vertex_id', 'N/A'))} (relevance: {r['relevance']:.2f})")
                if 'concept' in r:
                    print(f"      Concept: {r['concept']}")
            
        except Exception as e:
            print(f"⚠️ Error testing hybrid search: {e}")
    
    def test_reasoning(self):
        """Test reasoning engine"""
        
        print("\n=== Testing Reasoning Engine ===")
        
        try:
            # Test deductive reasoning
            from reasoning.deductive import DeductiveReasoning
            deducer = DeductiveReasoning(self.db)
            
            # Get some vertices to test with
            vertices = self.db.get_vertices('document', limit=3)
            
            if vertices:
                premises = [v['id'] for v in vertices]
                conclusions = deducer.infer(premises)
                
                print(f"\n✅ Deductive Reasoning Results: {len(conclusions)}")
                for i, c in enumerate(conclusions[:2], 1):
                    print(f"   {i}. {c['premise'][:50]} -> {c['conclusion'][:50]}")
            else:
                print("No documents available for deductive reasoning")
                
            # Test inductive reasoning
            from reasoning.inductive import InductiveReasoning
            inductor = InductiveReasoning(self.db)
            
            if vertices:
                examples = [v['id'] for v in vertices]
                generalization = inductor.infer(examples)
                
                print(f"\n✅ Inductive Reasoning: {generalization.get('summary', generalization.get('error'))}")
            else:
                print("No examples available for inductive reasoning")
                
            # Test abductive reasoning
            from reasoning.abductive import AbductiveReasoning
            abducder = AbductiveReasoning(self.db)
            
            if vertices:
                observations = [v['id'] for v in vertices[:2]]
                explanations = abducder.infer(observations)
                
                print(f"\n✅ Abductive Reasoning Results: {len(explanations)}")
                for i, e in enumerate(explanations[:2], 1):
                    print(f"   {i}. {e['explanation'][:50]} (confidence: {e['confidence']:.2f})")
            else:
                print("No observations available for abductive reasoning")
                
        except Exception as e:
            print(f"⚠️ Error testing reasoning: {e}")
    
    def test_stats(self):
        """Show system statistics"""
        
        print("\n=== System Statistics ===")
        
        stats = self.indexer.get_stats()
        
        for key, value in stats.items():
            print(f"   {key}: {value}")


if __name__ == "__main__":
    print("=== Vertex Engine Integration Test ===")
    
    test = CortexIntegrationTest()
    
    # Run tests
    test.test_stats()
    test.test_llm_slm_documents()
    test.test_hybrid_search()
    test.test_reasoning()
    
    print("\n✅ Vertex Engine integration test completed!")