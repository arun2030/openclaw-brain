"""LiteLLM embedding generation for Vertex Engine"""

import sys
import os
import requests
import json
from pathlib import Path
from typing import List, Optional

# Add vertex_engine directory to path for relative imports
vertex_engine_dir = Path(__file__).parent
sys.path.insert(0, str(vertex_engine_dir))

from config import LITELLM_URL, LITELLM_API_KEY, LITELLM_MODEL_EMBED, MAX_INPUT_LENGTH


class LiteLLMEmbedder:
    """Generate embeddings using LiteLLM proxy"""
    
    def __init__(self, base_url: str = None, api_key: str = None, model: str = None):
        self.base_url = base_url or LITELLM_URL
        self.api_key = api_key or LITELLM_API_KEY
        self.model = model or LITELLM_MODEL_EMBED
    
    def generate(self, text: str) -> Optional[List[float]]:
        """Generate embedding for text"""
        try:
            response = requests.post(
                f"{self.base_url}/v1/embeddings",
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': self.model,
                    'input': text[:MAX_INPUT_LENGTH],  # Limit input size
                    'encoding_format': 'float'
                },
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and len(data['data']) > 0:
                    return data['data'][0]['embedding']
            
            return None
            
        except Exception as e:
            print(f"⚠️ Embedding generation failed: {e}")
            return None
    
    def generate_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        embeddings = []
        for text in texts:
            embedding = self.generate(text)
            if embedding:
                embeddings.append(embedding)
            else:
                # Fallback: generate a dummy embedding
                embeddings.append([0.0] * 1024)
        return embeddings
    
    def get_model_info(self) -> dict:
        """Get LiteLLM model information"""
        try:
            response = requests.get(
                f"{self.base_url}/v1/models",
                headers={
                    'Authorization': f'Bearer {self.api_key}'
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                # Find embedding model
                for model in data.get('data', []):
                    if model['id'] == self.model:
                        return model
                return {'models': data.get('data', [])}
            
            return {'error': f"Status {response.status_code}"}
            
        except Exception as e:
            return {'error': str(e)}


# Quick test
if __name__ == "__main__":
    embedder = LiteLLMEmbedder()
    
    # Test model info
    print("=== LiteLLM Model Info ===")
    info = embedder.get_model_info()
    print(json.dumps(info, indent=2))
    
    # Test embedding
    print("\n=== Test Embedding ===")
    text = "Large Language Model (LLM) is a type of AI model trained on vast amounts of text data."
    embedding = embedder.generate(text)
    
    if embedding:
        print(f"✅ Generated {len(embedding)}-dimensional embedding")
        print(f"   First 5 values: {embedding[:5]}")
    else:
        print("❌ Failed to generate embedding")
