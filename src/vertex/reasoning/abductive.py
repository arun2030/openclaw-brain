"""Abductive Reasoning - Best explanation reasoning from observation"""

from typing import List, Dict


class AbductiveReasoning:
    """Best explanation reasoning: Observation → Best Explanation"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, observations: List[str], max_explanations: int = 10) -> List[Dict]:
        """
        Apply abductive reasoning.
        
        Logic: Find most likely explanation for observation
        
        Args:
            observations: List of observation vertex IDs or content strings
            max_explanations: Maximum number of explanations to return
            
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
            
            # Find potential explanations (vertices that could cause this)
            # Look for 'causes', 'relates_to', 'influenced_by' edges
            if obs_id:
                # Find incoming edges (causes)
                incoming_causes = self.db.get_incoming_edges(obs_id)
                
                for edge in incoming_causes:
                    if edge['edge_type'] in ['causes', 'relates_to']:
                        premise = self.db.get_vertex(edge['from_vertex'])
                        if premise:
                            confidence = edge['properties'].get('confidence', 0.5)
                            
                            explanations.append({
                                'explanation': premise['content'],
                                'confidence': confidence,
                                'edge_type': edge['edge_type'],
                                'source': 'graph_path',
                                'vertex_id': premise['id']
                            })
            
            # Fallback: content-based search
            # Search for containing terms
            if not obs_id or not explanations:
                results = self.db.execute_query(
                    "SELECT * FROM vertices WHERE content LIKE ?",
                    (f"%{obs_content}%",)
                )
                
                for result in results[:5]:
                    # Calculate confidence based on relevance
                    relevance = self._calculate_relevance(obs_content, result['content'])
                    
                    explanations.append({
                        'explanation': result['content'],
                        'confidence': relevance,
                        'source': 'content_match',
                        'vertex_id': result['id']
                    })
        
        # Sort by confidence
        explanations.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Deduplicate
        seen = set()
        unique = []
        for e in explanations:
            key = e.get('explanation')
            if key not in seen:
                seen.add(key)
                unique.append(e)
        
        return unique[:max_explanations]
    
    def _calculate_relevance(self, query: str, text: str) -> float:
        """Calculate relevance score between query and text"""
        from collections import Counter
        
        query_words = set(query.lower().split())
        text_words = set(text.lower().split())
        
        if not query_words:
            return 0.0
        
        overlap = query_words & text_words
        return len(overlap) / len(query_words)
    
    def explain_best(self, observation: str) -> Dict:
        """Generate explanation for the best explanation"""
        
        explanations = self.infer([observation], max_explanations=1)
        
        if explanations:
            return {
                'observation': observation,
                'best_explanation': explanations[0]['explanation'],
                'confidence': explanations[0]['confidence'],
                'source': explanations[0]['source'],
                'logic': 'Abductive reasoning: The best explanation for the observation is the most likely cause'
            }
        
        return {
            'observation': observation,
            'error': 'No explanations found',
            'confidence': 0.0
        }
