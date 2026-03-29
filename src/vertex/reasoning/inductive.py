"""Inductive Reasoning - Bottom-up reasoning from specific to general"""

from typing import List, Dict
import re
from collections import Counter


class InductiveReasoning:
    """Bottom-up reasoning: Examples → Generalization"""
    
    def __init__(self, db):
        self.db = db
    
    def infer(self, examples: List[str], max_terms: int = 10) -> Dict:
        """
        Apply inductive reasoning.
        
        Logic: Observe multiple examples → infer general pattern
        
        Args:
            examples: List of example vertex IDs or content strings
            max_terms: Number of common terms to return
            
        Returns:
            Generalization object with pattern and confidence
        """
        
        if not examples:
            return {
                'error': 'No examples provided',
                'confidence': 0.0
            }
        
        # Collect example content
        example_contents = []
        for example in examples:
            if isinstance(example, str) and len(example) == 16:
                # Try as vertex ID
                vertex = self.db.get_vertex(example)
                if vertex:
                    example_contents.append(vertex['content'])
            else:
                example_contents.append(str(example))
        
        if not example_contents:
            return {
                'error': 'No valid examples found',
                'confidence': 0.0
            }
        
        # Find common patterns
        common_terms = self._find_common_terms(example_contents, max_terms)
        shared_attributes = self._find_shared_attributes(example_contents)
        
        # Generate generalization
        pattern_description = self._describe_pattern(common_terms)
        
        generalization = {
            'pattern': common_terms,
            'shared_attributes': shared_attributes,
            'pattern_description': pattern_description,
            'confidence': min(0.5 + len(examples) * 0.1, 0.95),
            'examples_count': len(examples),
            'summary': f"Based on {len(examples)} examples, observed: {pattern_description}"
        }
        
        return generalization
    
    def _find_common_terms(self, texts: List[str], top_n: int = 10) -> List[str]:
        """Find common terms across texts"""
        word_counts = Counter()
        
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 
                      'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been'}
        
        for text in texts:
            words = re.findall(r'\b\w+\b', text.lower())
            filtered = [w for w in words if w not in stop_words and len(w) > 2]
            word_counts.update(filtered)
        
        return [word for word, _ in word_counts.most_common(top_n)]
    
    def _find_shared_attributes(self, texts: List[str]) -> Dict[str, List[str]]:
        """Find shared attributes across texts"""
        shared = {}
        
        for text in texts:
            # Find capitalized phrases (potential proper nouns)
            phrases = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', text)
            for phrase in phrases:
                if phrase in shared:
                    shared[phrase].append(text[:50])
                else:
                    shared[phrase] = [text[:50]]
        
        return {k: v for k, v in shared.items() if len(v) > 1}
    
    def _describe_pattern(self, terms: List[str]) -> str:
        """Generate human-readable pattern description"""
        if not terms:
            return "no common pattern detected"
        
        if len(terms) == 1:
            return f"focus on '{terms[0]}'"
        
        if len(terms) == 2:
            return f"center around '{terms[0]}' and '{terms[1]}'"
        
        return f"center around '{terms[0]}', '{terms[1]}', and '{terms[2]}'"
