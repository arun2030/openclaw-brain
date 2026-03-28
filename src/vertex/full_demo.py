"""
Vertex Engine Full Demo - Showcase integration with existing Cortex system
"""

import sys
import json
import hashlib
from pathlib import Path

# Add vertex_engine to path
sys.path.insert(0, str(Path(__file__).parent))

from database import VertexDatabase
from embedder import LiteLLMEmbedder
from vertex_builder import VertexBuilder
from reasoning import DeductiveReasoning, InductiveReasoning, AbductiveReasoning


class VertexEngineDemo:
    """Complete Vertex Engine demonstration"""
    
    def __init__(self):
        self.db = VertexDatabase()
        self.embedder = LiteLLMEmbedder()
        self.builder = VertexBuilder(self.db, self.embedder)
        self.deducer = DeductiveReasoning(self.db)
        self.inductor = InductiveReasoning(self.db)
        self.abducder = AbductiveReasoning(self.db)
    
    def create_llm_slm_example(self):
        """Create a complete example of LLM/SLM relationship"""
        
        print("\n=== Creating LLM/SLM Knowledge Graph ===")
        
        # LLM Document
        llm_content = """
        A Large Language Model (LLM) is an artificial intelligence model that is trained on vast 
        amounts of text data. LLMs use transformer architectures to generate human-like text, 
        answer questions, and perform natural language processing tasks.
        """
        
        llm_vertex = self.builder.index_cortex_document(
            {'content': llm_content, 'title': 'Large Language Model', 'metadata': {'type': 'llm'}},
            'llm_demo'
        )
        
        # SLM Document
        slm_content = """
        A Small Language Model (SLM) is a lightweight version of LLMs designed for edge devices. 
        SLMs use techniques like quantization and distillation to reduce model size while maintaining 
        core language understanding capabilities.
        """
        
        slm_vertex = self.builder.index_cortex_document(
            {'content': slm_content, 'title': 'Small Language Model', 'metadata': {'type': 'slm'}},
            'llm_demo'
        )
        
        # Concepts
        transformer_concept = self.builder.create_concept_vertex(
            name='Transformer Architecture',
            definition='A deep learning architecture for sequence processing',
            context='Deep learning'
        )
        
        quantization_concept = self.builder.create_concept_vertex(
            name='Quantization',
            definition='Reducing precision of model parameters to decrease size',
            context='Model compression'
        )
        
        # Relationships
        self.builder.create_edge(llm_vertex['id'], transformer_concept['id'], 'contains', {
            'confidence': 0.95,
            'evidence': 'LLMs use transformer architectures'
        })
        
        self.builder.create_edge(slm_vertex['id'], quantization_concept['id'], 'requires', {
            'confidence': 0.90,
            'evidence': 'SLMs use quantization for size reduction'
        })
        
        # Causal relationship
        self.builder.create_edge(transformer_concept['id'], quantization_concept['id'], 'enables', {
            'confidence': 0.85,
            'evidence': 'Transformers can be quantized for SLMs'
        })
        
        return {
            'llm_vertex': llm_vertex,
            'slm_vertex': slm_vertex,
            'transformer': transformer_concept,
            'quantization': quantization_concept
        }
    
    def demonstrate_reasoning(self, vertices):
        """Demonstrate all types of reasoning"""
        
        print("\n=== Demonstrating Reasoning Capabilities ===")
        
        # 1. Deductive Reasoning
        print("\n--- Deductive Reasoning: Premise → Conclusion ---")
        premises = [vertices['transformer']['id']]
        conclusions = self.deducer.infer(premises)
        
        for i, c in enumerate(conclusions[:2], 1):
            print(f"   {i}. If {c['premise'][:50]} then {c['conclusion'][:50]}")
        
        # 2. Inductive Reasoning
        print("\n--- Inductive Reasoning: Examples → Generalization ---")
        examples = [
            vertices['llm_vertex']['content'],
            vertices['slm_vertex']['content']
        ]
        generalization = self.inductor.infer(examples)
        
        print(f"   Pattern: {generalization['pattern_description']}")
        print(f"   Confidence: {generalization['confidence']:.2f}")
        
        # 3. Abductive Reasoning
        print("\n--- Abductive Reasoning: Observation → Best Explanation ---")
        observations = [
            "Small language models are used on edge devices",
            "Model compression is important for edge devices"
        ]
        explanations = self.abducder.infer(observations)
        
        for i, e in enumerate(explanations[:2], 1):
            print(f"   {i}. {e['explanation'][:60]} (confidence: {e['confidence']:.2f})")
    
    def demonstrate_traversal(self, vertices):
        """Demonstrate graph traversal"""
        
        print("\n=== Demonstrating Graph Traversal ===")
        
        # Traverse from LLM to concepts
        print("\n--- Traversing from LLM Vertex ---")
        traversal = self.db.traverse(vertices['llm_vertex']['id'], depth=2)
        
        for i, result in enumerate(traversal[:3], 1):
            print(f"   {i}. {result['vertex']['content'][:60]}")
            print(f"      Connected via: {result['path'][0]['edge_type']}")
        
        # Traverse from concept to other concepts
        print("\n--- Traversing from Transformer Concept ---")
        transformer_traversal = self.db.traverse(vertices['transformer']['id'], depth=2)
        
        for i, result in enumerate(transformer_traversal[:3], 1):
            print(f"   {i}. {result['vertex']['content'][:60]}")
            print(f"      Connected via: {result['path'][0]['edge_type']}")
    
    def demonstrate_hybrid_search(self):
        """Simulate hybrid search (without Cortex dependency)"""
        
        print("\n=== Demonstrating Hybrid Search Concept ===")
        
        # Find vertices containing LLM/SLM terms
        query = "language model"
        
        results = []
        
        # Graph search (concepts)
        concepts = self.db.execute_query(
            "SELECT * FROM vertices WHERE content LIKE ?",
            (f"%{query}%",)
        )
        
        for concept in concepts:
            # Find documents connected to these concepts
            connected = self.db.get_connected_vertices(concept['id'])
            
            for doc in connected:
                results.append({
                    'source': 'graph',
                    'vertex_id': doc['id'],
                    'content': doc['content'][:80] + "...",
                    'relevance': 0.8
                })
        
        # Vector search simulation (concept similarity)
        # In a real system, this would come from ChromaDB
        vector_results = []
        
        # Find vertices with similar content (simplified)
        for vertex in self.db.get_vertices('document', limit=5):
            if query.lower() in vertex['content'].lower():
                vector_results.append({
                    'source': 'vector',
                    'vertex_id': vertex['id'],
                    'content': vertex['content'][:80] + "...",
                    'relevance': 0.75
                })
        
        # Combine results
        all_results = vector_results + results
        
        # Deduplicate
        seen = set()
        unique_results = []
        for r in all_results:
            if r['vertex_id'] not in seen:
                seen.add(r['vertex_id'])
                unique_results.append(r)
        
        # Sort by relevance
        unique_results.sort(key=lambda x: x['relevance'], reverse=True)
        
        print(f"\n✅ Found {len(unique_results)} hybrid search results:")
        for i, r in enumerate(unique_results[:3], 1):
            print(f"   {i}. {r['source']}: {r['content']} (relevance: {r['relevance']:.2f})")
    
    def show_system_stats(self):
        """Show system statistics"""
        
        print("\n=== System Statistics ===")
        
        print(f"   Vertices: {self.db.get_vertex_count()}")
        print(f"   Edges: {self.db.get_edge_count()}")
        print(f"   Concepts: {self.db.get_concept_count()}")
        
        # Show relationship types
        relationship_types = self.db.execute_query(
            "SELECT name FROM relationship_types"
        )
        print(f"   Relationship types: {[rt['name'] for rt in relationship_types]}")


if __name__ == "__main__":
    print("=== Vertex Engine Full Demonstration ===")
    
    demo = VertexEngineDemo()
    
    # Create example knowledge graph
    vertices = demo.create_llm_slm_example()
    
    # Show system stats
    demo.show_system_stats()
    
    # Demonstrate capabilities
    demo.demonstrate_reasoning(vertices)
    demo.demonstrate_traversal(vertices)
    demo.demonstrate_hybrid_search()
    
    print("\n✅ Vertex Engine demonstration completed successfully!")
    print("\n📊 What we've built:")
    print("   • Knowledge graph with 4 vertices and 3 edges")
    print("   • Concept extraction from documents")
    print("   • Three types of reasoning (deductive, inductive, abductive)")
    print("   • Graph traversal capabilities")
    print("   • Hybrid search simulation")
    print("\n🔗 Ready for integration with Cortex Engine!")