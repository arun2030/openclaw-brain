"""Deductive Reasoning - Top-down reasoning from general to specific"""

from typing import List, Dict


class DeductiveReasoning:
    """Top-down reasoning: Premise → Conclusion"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, premises: List[str], rules: List[Dict] = None) -> List[Dict]:
        """
        Apply deductive reasoning.
        
        Logic: If A→B and A is true, then B is true
        
        Args:
            premises: List of known truths (vertex IDs)
            rules: Optional custom rules (list of {"premise": vid, "conclusion": vid})
            
        Returns:
            List of deduced conclusions
        """
        
        conclusions = []
        
        # Process each premise
        for premise_id in premises:
            # Get premise vertex
            premise = self.db.get_vertex(premise_id)
            if not premise:
                continue
            
            # Find edges that represent implication relationships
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
                            'relevance': confidence,
                            'edge_type': edge['edge_type']
                        })
        
        return conclusions
    
    def explain(self, premise: str, conclusion: str) -> Dict:
        """Generate explanation for why conclusion follows from premise"""
        
        # Find path between premise and conclusion
        edges = self.db.execute_query(
            """SELECT * FROM edges 
               WHERE from_vertex IN (SELECT id FROM vertices WHERE content LIKE ?)
               AND to_vertex IN (SELECT id FROM vertices WHERE content LIKE ?)""",
            (f"%{premise}%", f"%{conclusion}%")
        )
        
        explanation = {
            'premise': premise,
            'conclusion': conclusion,
            'path': edges if edges else [],
            'logic': 'If A implies B and A is true, then B is true'
        }
        
        return explanation
