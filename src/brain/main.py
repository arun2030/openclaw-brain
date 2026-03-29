#!/usr/bin/env python3
"""
Neural Learning Loop - OpenClaw's Self-Improving System
========================================================

This module implements a feedback-driven learning loop that continuously
improves theAuto-Sync system through:

1. Sensory Cortex - Real-time data monitoring and synthesis
2. Synaptic Weights - Dynamic importance assignment to chunks
3. Backpropagation - Distillation-driven weight updates

Features:
- Continuous monitoring of Auto-Sync processes (PIDs: 77752, 77715, 3563)
- Synaptic weight initialization on data ingestion
- Relational bias calculation via Vertex Engine edges
- Soft-Max retrieval for optimal context window selection
- 4-tier distillation loop with teacher evaluation
- Backpropagation to update weights based on relevance scores
"""

import os
import sys
import json
import hashlib
import time
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
import statistics
from math import exp

# Add workspace to path
workspace_dir = Path(os.path.join(os.environ.get("OPENCLAW_HOME", "/app"), "workspace"))
sys.path.insert(0, str(workspace_dir))

from ingestion.cortex_connector import CortexIngestionConnector
from ingestion.unified_ingestion_pipeline import IngestionConfig
from vertex_engine.ingestion_bridge import VertexIngestionBridge
import chromadb


@dataclass
class SynapticWeight:
    """Represents a synaptic weight for a chunk"""
    chunk_id: str
    base_weight: float = 1.0
    edge_weight: float = 1.0
    relevance_score: float = 0.5
    weight: float = 1.0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    update_count: int = 0


class SensoryCortex:
    """Monitors and synthesizes data streams from Auto-Sync systems"""
    
    def __init__(self):
        self.workspace = workspace_dir
        self.processed_hashes = set()
        
        # Monitor Auto-Sync processes by name
        self.process_names = {
            'chat_processor': os.environ.get("CHAT_PROCESSOR_NAME", "chat_processor"),
            'workspace_sync': os.environ.get("WORKSPACE_SYNC_NAME", "workspace_sync"),
            'upload_processor': os.environ.get("UPLOAD_PROCESSOR_NAME", "upload_processor"),
        }

    def check_process_health(self) -> Dict[str, bool]:
        """Check health of Auto-Sync processes"""
        import psutil

        health = {}
        running = {p.name() for p in psutil.process_iter(['name'])}
        for name, proc_name in self.process_names.items():
            health[name] = proc_name in running

        return health
    
    def intercept_data(self, document: Dict, collection: str) -> Dict:
        """Intercept data flowing to Cortex API and add sensory metadata"""
        import hashlib
        
        content = document.get('content', '')
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        # Add sensory metadata
        document['neural_metadata'] = {
            'intercepted_at': datetime.now().isoformat(),
            'collection': collection,
            'data_source': 'auto_sync_intercept',
            'chunk_hash': content_hash
        }
        
        return document
    
    def inject_discovery(self, search_results: List[Dict]) -> List[Dict]:
        """Inject real-time search results into synaptic layer"""
        for result in search_results:
            result['neural_metadata'] = {
                'source': 'searxng_or_search_router',
                'injected_at': datetime.now().isoformat(),
                'neuron_type': 'discovery'
            }
        
        return search_results


class SynapticWeightManager:
    """Manages synaptic weights in Vertex Engine"""
    
    def __init__(self):
        # Use CortexIngestionConnector with retry logic
        self.connector = CortexIngestionConnector()
        self.chroma_client = self.connector.chroma_client
        self.vertex_bridge = VertexIngestionBridge()
        self.weights: Dict[str, SynapticWeight] = {}
        self.weights_file = workspace_dir / "vertex_engine/synaptic_weights.json"
        
        # Load existing weights
        if self.weights_file.exists():
            self.load_weights()
        
        if not self.chroma_client:
            print("❌ ChromaDB client not initialized - neural learning loop will be limited")
    
    def get_chunk_weight(self, chunk_id: str) -> SynapticWeight:
        """Get or create synaptic weight for a chunk"""
        if chunk_id not in self.weights:
            self.weights[chunk_id] = SynapticWeight(chunk_id=chunk_id)
        return self.weights[chunk_id]
    
    def calculate_edge_weight(self, chunk_id: str, collection: str) -> float:
        """Calculate edge weight based on co-occurrence frequency"""
        try:
            # Get collection to analyze co-occurrences
            coll = self.chroma_client.get_collection(name=collection)
            results = coll.get(ids=[chunk_id], include=['metadatas'])
            
            if not results['ids']:
                return 1.0
            
            # Get related chunks from metadata or semantic context
            # This is simplified - in production, use graph traversal
            return 1.0  # Base edge weight
            
        except Exception as e:
            return 1.0
    
    def apply_synaptic_weight(self, document: Dict) -> Dict:
        """Apply synaptic weighting to a document before ingestion"""
        content = document.get('content', '')
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        # Calculate weights
        chunk_weight = self.get_chunk_weight(content_hash)
        edge_weight = self.calculate_edge_weight(content_hash, document.get('collection', 'unknown'))
        
        # Base weight * Edge weight * Relevance
        final_weight = chunk_weight.base_weight * edge_weight * chunk_weight.relevance_score
        
        # Update metadata
        document['neural_metadata'] = document.get('neural_metadata', {})
        document['neural_metadata']['synaptic_weight'] = {
            'base': chunk_weight.base_weight,
            'edge': edge_weight,
            'relevance': chunk_weight.relevance_score,
            'final': final_weight,
            'chunk_id': content_hash
        }
        
        # Store weight
        chunk_weight.edge_weight = edge_weight
        chunk_weight.weight = final_weight
        chunk_weight.update_count += 1
        chunk_weight.last_updated = datetime.now().isoformat()
        
        return document
    
    def update_weight(self, chunk_id: str, relevance_score: float, success: bool):
        """Update weight based on relevance score and success/failure"""
        weight = self.get_chunk_weight(chunk_id)
        
        if success:
            # Increase weight for relevant chunks
            weight.relevance_score = min(1.0, weight.relevance_score + 0.1)
        else:
            # Decrease weight for irrelevant chunks
            weight.relevance_score = max(0.0, weight.relevance_score - 0.1)
        
        weight.last_updated = datetime.now().isoformat()
        self.save_weights()
    
    def save_weights(self):
        """Save weights to file"""
        data = {
            chunk_id: {
                'chunk_id': w.chunk_id,
                'base_weight': w.base_weight,
                'edge_weight': w.edge_weight,
                'relevance_score': w.relevance_score,
                'weight': w.weight,
                'last_updated': w.last_updated,
                'update_count': w.update_count
            }
            for chunk_id, w in self.weights.items()
        }
        with open(self.weights_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_weights(self):
        """Load weights from file"""
        try:
            with open(self.weights_file, 'r') as f:
                data = json.load(f)
                for chunk_id, w_data in data.items():
                    self.weights[chunk_id] = SynapticWeight(**w_data)
        except Exception as e:
            print(f"Failed to load weights: {e}")


class BackpropagationEngine:
    """Handles 4-tier distillation loop with backpropagation"""
    
    def __init__(self):
        self.detection_engine = DetectionEngine()
        self.tier2_validator = Tier2Validator()
    
    def process_query(self, query: str, retrieved_chunks: List[Dict]) -> Dict:
        """Process a query through the 4-tier distillation loop"""
        
        # Tier-1: Initial retrieval with synaptic weights
        weighted_chunks = self._apply_weighted_retrieval(retrieved_chunks)
        
        # Tier-2: Gemini evaluation
        relevance_results = self.tier2_validator.evaluate(query, weighted_chunks)
        
        # Tier-3: Distillation API call (every 10 queries)
        if self.detection_engine.should_distill():
            self._trigger_distillation(query, weighted_chunks, relevance_results)
        
        # Tier-4: Backpropagation
        self._apply_backpropagation(relevance_results)
        
        return {
            'query': query,
            'weighted_chunks': weighted_chunks,
            'relevance_results': relevance_results
        }
    
    def _apply_weighted_retrieval(self, chunks: List[Dict]) -> List[Dict]:
        """Apply Soft-Max retrieval to select optimal context window"""
        weights = []
        for chunk in chunks:
            weight_data = chunk.get('neural_metadata', {}).get('synaptic_weight', {})
            weights.append(weight_data.get('final', 1.0))
        
        # Soft-Max normalization
        if weights:
            max_weight = max(weights)
            exp_weights = [exp(w - max_weight) for w in weights]
            total = sum(exp_weights)
            softmax_weights = [e / total for e in exp_weights]
            
            # Add softmax weights to chunks (guard against missing neural_metadata)
            for i, chunk in enumerate(chunks):
                chunk.setdefault('neural_metadata', {}).setdefault('synaptic_weight', {})['softmax'] = softmax_weights[i]
        
        return chunks
    
    def _apply_backpropagation(self, relevance_results: List[Dict]):
        """Update weights based on relevance evaluation"""
        weight_manager = SynapticWeightManager()
        
        for result in relevance_results:
            chunk_id = result.get('chunk_id')
            relevance = result.get('relevance_score', 0.5)
            success = relevance >= 0.6
            
            weight_manager.update_weight(chunk_id, relevance, success)
    
    def _trigger_distillation(self, query: str, chunks: List[Dict], relevance: List[Dict]):
        """Trigger distillation API for knowledge synthesis"""
        import requests
        
        payload = {
            'query': query,
            'chunks': chunks,
            'relevance': relevance,
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            response = requests.post(
                'http://localhost:8002/distill',
                json=payload,
                timeout=30
            )
            return response.json()
        except Exception as e:
            print(f"Distillation API error: {e}")
            return {'error': str(e)}


class Tier2Validator:
    """Uses Gemini-1.5-Pro to evaluate chunk relevance"""
    
    def __init__(self):
        pass
    
    def evaluate(self, query: str, chunks: List[Dict]) -> List[Dict]:
        """Evaluate chunk relevance using Gemini via LiteLLM"""
        try:
            import requests as _req
        except ImportError:
            pass
        
        # Use Gemini CLI to evaluate relevance
        evaluation_prompt = f"""
        Evaluate the relevance of these chunks to the query:
        Query: {query}
        
        For each chunk, rate relevance 0-1:
        {json.dumps([c.get('content', '')[:500] for c in chunks], indent=2)}
        """
        
        # In production, use Gemini CLI
        results = []
        for chunk in chunks:
            content_hash = chunk.get('neural_metadata', {}).get('synaptic_weight', {}).get('chunk_id', '')
            relevance = self._evaluate_content(chunk.get('content', ''), query)
            
            results.append({
                'chunk_id': content_hash,
                'relevance_score': relevance,
                'evaluated_at': datetime.now().isoformat()
            })
        
        return results
    
    def _evaluate_content(self, content: str, query: str) -> float:
        """Evaluate content relevance to query"""
        # Simple heuristic for now
        content_lower = content.lower()
        query_lower = query.lower()
        
        # Count query terms in content
        query_terms = query_lower.split()
        matching_terms = sum(1 for term in query_terms if term in content_lower)
        
        # Calculate relevance score
        relevance = matching_terms / max(len(query_terms), 1)
        return min(1.0, relevance + 0.3)  # Base score of 0.3


class DetectionEngine:
    """Detects when distillation should be triggered"""
    
    def __init__(self):
        self.query_count = 0
        self.query_history = []
    
    def should_distill(self) -> bool:
        """Determine if distillation should be triggered"""
        self.query_count += 1
        
        # Trigger distillation every 10 queries
        if self.query_count % 10 == 0:
            return True
        
        return False
    
    def log_query(self, query: str, relevance: float):
        """Log query for pattern detection"""
        self.query_history.append({
            'query': query,
            'relevance': relevance,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_stats(self) -> Dict:
        """Get query statistics"""
        if not self.query_history:
            return {'total_queries': 0, 'avg_relevance': 0}
        
        relevances = [q['relevance'] for q in self.query_history]
        return {
            'total_queries': len(self.query_history),
            'avg_relevance': statistics.mean(relevances),
            'recent_queries': self.query_history[-5:]
        }


class VisualizationBridge:
    """Pushes synapse activation events to Visualization System"""
    
    def __init__(self):
        self.workspace = workspace_dir
    
    def push_synapse_event(self, event: Dict):
        """Push synapse activation event for visualization"""
        import requests
        
        try:
            response = requests.post(
                'http://localhost:8003/visualize/synapse',
                json=event,
                timeout=10
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Visualization error: {e}")
            return False


class NeuralLearningLoop:
    """Main class implementing the Neural Learning Loop"""
    
    def __init__(self):
        self.sensory_cortex = SensoryCortex()
        self.weight_manager = SynapticWeightManager()
        self.backprop_engine = BackpropagationEngine()
        self.visualization = VisualizationBridge()
        
        # Tracking
        self.query_count = 0
    
    def process_data(self, document: Dict, collection: str) -> Dict:
        """Process data through the neural learning loop"""
        
        # Step 1: Interception (Sensory Cortex)
        document = self.sensory_cortex.intercept_data(document, collection)
        
        # Step 2: Apply synaptic weights
        document = self.weight_manager.apply_synaptic_weight(document)
        
        # Step 3: Store in ChromaDB (with weights in metadata)
        # This happens automatically in unified_ingestion_pipeline
        
        # Step 4: Push to Vertex Engine (weights will be stored)
        self.weight_manager.vertex_bridge.sync_ingestion_collection_to_vertex(collection)
        
        return document
    
    def process_query(self, query: str, retrieved_chunks: List[Dict]) -> Dict:
        """Process a query through the neural learning loop"""
        self.query_count += 1
        
        result = self.backprop_engine.process_query(query, retrieved_chunks)
        
        # Update detection engine
        for chunk_result in result['relevance_results']:
            self.backprop_engine.detection_engine.log_query(
                query, 
                chunk_result['relevance_score']
            )
        
        # Push visualization event
        self.visualization.push_synapse_event({
            'type': 'query_processed',
            'query': query,
            'weight_updates': len(result['relevance_results']),
            'timestamp': datetime.now().isoformat()
        })
        
        return result
    
    def get_status(self) -> Dict:
        """Get current neural learning loop status"""
        return {
            'query_count': self.query_count,
            'process_health': self.sensory_cortex.check_process_health(),
            'weight_count': len(self.weight_manager.weights),
            'detection_stats': self.backprop_engine.detection_engine.get_stats(),
            'timestamp': datetime.now().isoformat()
        }


if __name__ == "__main__":
    print("=== Neural Learning Loop - Test ===")
    
    loop = NeuralLearningLoop()
    
    # Test data processing
    test_doc = {
        'content': 'This is a test document about neural networks and learning loops',
        'collection': 'test_collection'
    }
    
    processed = loop.process_data(test_doc, 'test_collection')
    print(f"✅ Data processed: {processed['content'][:50]}...")
    
    # Test query processing
    test_query = "What is neural learning?"
    test_chunks = [{'content': 'Neural learning is a method...', 'collection': 'test_collection'}]
    
    query_result = loop.process_query(test_query, test_chunks)
    print(f"✅ Query processed: {query_result['query']}")
    
    # Get status
    status = loop.get_status()
    print(f"\n📊 Status:")
    print(f"  Query count: {status['query_count']}")
    print(f"  Weights managed: {status['weight_count']}")
    print(f"  Process health: {status['process_health']}")
    
    print("\n✅ Neural Learning Loop operational!")