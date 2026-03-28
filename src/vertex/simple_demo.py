"""
Vertex Engine Simple Demonstration - Clean test without conflicts
"""

import sys
from pathlib import Path

# Add vertex_engine to path
sys.path.insert(0, str(Path(__file__).parent))

from database import VertexDatabase
from embedder import LiteLLMEmbedder
from vertex_builder import VertexBuilder
from reasoning import DeductiveReasoning, InductiveReasoning, AbductiveReasoning


class SimpleDemo:
    """Simple Vertex Engine demonstration"""
    
    def __init__(self):
        self.db = VertexDatabase()
        self.embedder = LiteLLMEmbedder()
        self.builder = VertexBuilder(self.db, self.embedder)
    
    def create_clean_example(self):
        """Create a clean example knowledge graph"""
        
        print("\n=== Creating Clean Knowledge Graph ===")
        
        # Clean up any existing test data
        self.db.execute_query("DELETE FROM vertices WHERE id LIKE 'test%'")
        self.db.execute_query("DELETE FROM edges WHERE from_vertex LIKE 'test%' OR to_vertex LIKE 'test%'")
        self.db.execute_query("DELETE FROM concepts WHERE vertex_id LIKE 'test%'")
        self.db.conn.commit()
        
        # LLM Document
        llm_content = """
        Large Language Models (LLMs) are advanced AI systems that can understand and generate human-like text.
        They are trained on massive datasets and use transformer architectures to process language.
        """
        
        llm_vertex = self.builder.create_vertex_from_text(
            content=llm_content,
            vertex_type="document",
            title="Large Language Model",
            properties={'type': 'llm'},
            cortex_collection='llm_demo'
        )
        
        # SLM Document
        slm_content = """
        Small Language Models (SLMs) are lightweight versions of LLMs designed for edge devices.
        They use techniques like quantization to reduce model size while maintaining core capabilities.
        """
        
        slm_vertex = self.builder.create_vertex_from_text(
            content=slm_content,
            vertex_type="document",
            title="Small Language Model",
            properties={'type': 'slm'},
            cortex_collection='llm_demo'
        )
        
        # Create concepts
        transformer_concept = self.builder.create_concept_vertex(
            name='Transformer Architecture',
            definition='A deep learning architecture for sequence processing',
            context='Deep learning'
        )
        transformer_concept = self.db.get_vertex(transformer_concept['id'])
        
        quantization_concept = self.builder.create_concept_vertex(
            name='Quantization',
            definition='Reducing precision of model parameters to decrease size',
            context='Model compression'
        )
        quantization_concept = self.db.get_vertex(quantization_concept['id'])
        
        # Create relationships
        self.db.create_edge(
            from_vertex=llm_vertex['id'],
            to_vertex=transformer_concept['id'],
            edge_type='uses',
            properties={'confidence': 0.95, 'evidence': 'LLMs use transformer architectures'}
        )
        
        self.db.create_edge(
            from_vertex=slm_vertex['id'],
            to_vertex=quantization_concept['id'],
            edge_type='requires',
            properties={'confidence': 0.90, 'evidence': 'SLMs use quantization for size reduction'}
        )
        
        # Causal relationship
        self.db.create_edge(
            from_vertex=transformer_concept['id'],
            to_vertex=quantization_concept['id'],
            edge_type='enables',
            properties={'confidence': 0.85, 'evidence': 'Transformers can be quantized for SLMs'}
        )
        
        return {
            'llm_vertex': llm_vertex,
            'slm_vertex': slm_vertex,
            'transformer': transformer_concept,
            'quantization': quantization_concept
        }
    
    def demonstrate_reasoning(self, vertices):
        """Demonstrate reasoning capabilities"""
        
        print("\n=== Demonstrating Reasoning ===")
        
        # 1. Deductive Reasoning
        print("\n--- Deductive Reasoning ---")
        deducer = DeductiveReasoning(self.db)
        premises = [vertices['transformer']['id']]
        conclusions = deducer.infer(premises)
        
        for i, c in enumerate(conclusions[:2], 1):
            print(f"   {i}. If {c['premise'][:50]} then {c['conclusion'][:50]}")
        
        # 2. Inductive Reasoning
        print("\n--- Inductive Reasoning ---")
        inductor = InductiveReasoning(self.db)
        examples = [
            vertices['llm_vertex']['content'],
            vertices['slm_vertex']['content']
        ]
        generalization = inductor.infer(examples)
        
        print(f"   Pattern: {generalization['pattern_description']}")
        print(f"   Confidence: {generalization['confidence']:.2f}")
        
        # 3. Abductive Reasoning
        print("\n--- Abductive Reasoning ---")
        abducder = AbductiveReasoning(self.db)
        observations = [
            "Small language models are used on edge devices",
            "Model compression is important for edge devices"
        ]
        explanations = abducder.infer(observations)
        
        for i, e in enumerate(explanations[:2], 1):
            print(f"   {i}. {e['explanation'][:60]} (confidence: {e['confidence']:.2f})")
    
    def demonstrate_traversal(self, vertices):
        """Demonstrate graph traversal"""
        
        print("\n=== Demonstrating Graph Traversal ===")
        
        # Traverse from LLM to concepts
        print("\n--- Traversing from LLM ---")
        traversal = self.db.traverse(vertices['llm_vertex']['id'], depth=2)
        
        for i, result in enumerate(traversal[:3], 1):
            print(f"   {i}. {result['vertex']['content'][:60]}")
            if result['path'] and len(result['path']) > 0:
                path_info = result['path'][0]
                edge_type = path_info.get('edge_type') if isinstance(path_info, dict) else "unknown"
                print(f"      Connected via: {edge_type}")
    
    def show_system_stats(self):
        """Show system statistics"""
        
        print("\n=== System Statistics ===")
        
        print(f"   Vertices: {self.db.get_vertex_count()}")
        print(f"   Edges: {self.db.get_edge_count()}")
        print(f"   Concepts: {self.db.get_concept_count()}")


if __name__ == "__main__":
    print("=== Vertex Engine Simple Demonstration ===")
    
    demo = SimpleDemo()
    
    # Create example knowledge graph
    vertices = demo.create_clean_example()
    
    # Show system stats
    demo.show_system_stats()
    
    # Demonstrate capabilities
    demo.demonstrate_reasoning(vertices)
    demo.demonstrate_traversal(vertices)
    
    print("\n✅ Vertex Engine simple demonstration completed!")