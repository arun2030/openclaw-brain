"""
Reasoning Engine - Multi-type reasoning for Vertex Engine

- Deductive Reasoning: Top-down from general to specific
- Inductive Reasoning: Bottom-up from specific to general  
- Abductive Reasoning: Best explanation from observation
"""

import json


class DeductiveReasoning:
    """Top-down reasoning: Premise → Conclusion"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, premises: list, rules: list = None) -> list:
        """
        Apply deductive reasoning.
        
        Logic: If A→B and A is true, then B is true
        
        Args:
            premises: List of known truths (vertex IDs)
            rules: List of implication rules (premise_vertex -> conclusion_vertex)
            
        Returns:
            List of deduced conclusions
        """
        
        conclusions = []
        
        for premise_id in premises:
            # Get premise vertex
            premise = self.db.get_vertex(premise_id)
            if not premise:
                continue
            
            # Find edges that represent "implies" relationships
            edges = self.db.get_outgoing_edges(premise_id)
            
            for edge in edges:
                if edge['edge_type'] in ['causes', 'extends', 'implies']:
                    # Apply the rule
                    conclusion_id = edge['to_vertex']
                    conclusion = self.db.get_vertex(conclusion_id)
                    
                    if conclusion:
                        confidence = edge['properties'].get('confidence', 0.5)
                        
                        conclusions.append({
                            'premise': premise['content'],
                            'conclusion': conclusion['content'],
                            'vertices': {
                                'premise': premise_id,
                                'conclusion': conclusion_id
                            },
                            'relevance': confidence
                        })
        
        return conclusions


class InductiveReasoning:
    """Bottom-up reasoning: Examples → Generalization"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, examples: list) -> dict:
        """
        Apply inductive reasoning.
        
        Logic: Observe multiple examples → infer general pattern
        
        Args:
            examples: List of example vertex IDs
            
        Returns:
            Generalization object with pattern and confidence
        """
        
        if not examples:
            return {'error': 'No examples provided'}
        
        # Collect example content
        example_contents = []
        for example_id in examples:
            vertex = self.db.get_vertex(example_id)
            if vertex:
                example_contents.append(vertex['content'])
        
        if not example_contents:
            return {'error': 'No valid examples found'}
        
        # Simple pattern detection (for production, use LLM)
        # Find common terms across examples
        common_terms = self._find_common_terms(example_contents)
        
        # Generate generalization
        generalization = {
            'pattern': common_terms,
            'confidence': min(0.5 + len(examples) * 0.1, 0.95),
            'examples_count': len(examples),
            'summary': f"Based on {len(examples)} examples, observed common patterns"
        }
        
        return generalization
    
    def _find_common_terms(self, texts: list, top_n: int = 5) -> list:
        """Find common terms across texts"""
        from collections import Counter
        import re
        
        word_counts = Counter()
        
        for text in texts:
            words = re.findall(r'\b\w+\b', text.lower())
            word_counts.update(words)
        
        return [word for word, _ in word_counts.most_common(top_n)]


class AbductiveReasoning:
    """Best explanation reasoning: Observation → Best Explanation"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, observations: list) -> list:
        """
        Apply abductive reasoning.
        
        Logic: Find most likely explanation for observation
        
        Args:
            observations: List of observation vertex IDs or content
            
        Returns:
            List of possible explanations sorted by plausibility
        """
        
        explanations = []
        
        for obs in observations:
            # Try to find as vertex ID first, then as content
            if isinstance(obs, str) and len(obs) == 16:
                obs_vertex = self.db.get_vertex(obs)
            else:
                obs_vertex = None
            
            if obs_vertex:
                obs_id = obs_vertex['id']
                obs_content = obs_vertex['content']
            else:
                obs_content = str(obs)
                obs_id = None
            
            # Find vertices that could explain this observation
            # Look for 'causes', 'relates_to' edges pointing to this observation
            if obs_id:
                incoming = self.db.get_incoming_edges(obs_id)
                
                for edge in incoming:
                    if edge['edge_type'] in ['causes', 'relates_to']:
                        premise = self.db.get_vertex(edge['from_vertex'])
                        if premise:
                            explanations.append({
                                'explanation': premise['content'],
                                'confidence': edge['properties'].get('confidence', 0.5),
                                'edge_type': edge['edge_type']
                            })
            
            # Fallback: search for related content
            if not explanations:
                # Search for containing terms
                results = self.db.execute_query(
                    "SELECT * FROM vertices WHERE content LIKE ?",
                    (f"%{obs_content}%",)
                )
                
                for result in results[:5]:
                    explanations.append({
                        'explanation': result['content'],
                        'confidence': 0.3,
                        'source': 'content_match'
                    })
        
        # Sort by confidence
        explanations.sort(key=lambda x: x['confidence'], reverse=True)
        
        return explanations[:10]  # Return top 10


# Quick test
if __name__ == "__main__":
    from database import VertexDatabase
    
    print("=== Reasoning Engine Test ===")
    
    db = VertexDatabase()
    
    # Test Deductive
    print("\n--- Testing Deductive Reasoning ---")
    deducer = DeductiveReasoning(db)
    
    # Get a vertex
    vertices = db.get_vertices('document', limit=1)
    if vertices:
        premises = [vertices[0]['id']]
        conclusions = deducer.infer(premises)
        print(f"✅ Deductions: {len(conclusions)}")
        for c in conclusions[:2]:
            print(f"   {c['premise'][:50]} -> {c['conclusion'][:50]}")
    
    # Test Inductive
    print("\n--- Testing Inductive Reasoning ---")
    inductor = InductiveReasoning(db)
    
    # Get some document vertices
    docs = db.get_vertices('document', limit=3)
    if docs:
        example_ids = [d['id'] for d in docs]
        generalization = inductor.infer(example_ids)
        print(f"✅ Generalization: {generalization.get('summary', generalization.get('error'))}")
    
    # Test Abductive
    print("\n--- Testing Abductive Reasoning ---")
    abducder = AbductiveReasoning(db)
    
    # Use a concept as observation
    concepts = db.get_vertices('concept', limit=3)
    if concepts:
        obs_ids = [c['id'] for c in concepts[:2]]
        explanations = abducder.infer(obs_ids)
        print(f"✅ Explanations: {len(explanations)}")
        for e in explanations[:2]:
            print(f"   {e['explanation'][:50]} (confidence: {e['confidence']:.2f})")
