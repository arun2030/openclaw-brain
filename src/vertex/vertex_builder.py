import hashlib
import json
import re
from typing import List, Dict, Optional
from config import EMBEDDING_DIMS
from database import VertexDatabase
from embedder import LiteLLMEmbedder


class VertexBuilder:
    """Build vertices from Cortex documents and extract concepts"""
    
    def __init__(self, db: VertexDatabase = None, embedder: LiteLLMEmbedder = None):
        self.db = db or VertexDatabase()
        self.embedder = embedder or LiteLLMEmbedder()
    
    def create_vertex_from_text(
        self,
        content: str,
        vertex_type: str = "document",
        title: str = None,
        properties: Dict = None,
        cortex_collection: str = None,
        cortex_ref: str = None
    ) -> Optional[Dict]:
        """Create a vertex from text content"""
        
        # Generate vertex ID from content hash
        vid = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        # Check if vertex already exists
        existing = self.db.get_vertex(vid)
        if existing:
            print(f"⚠️ Vertex {vid} already exists")
            return existing
        
        # Generate embedding
        print(f"📦 Generating embedding for vertex {vid}...")
        embedding = self.embedder.generate(content)
        
        # Create vertex
        success = self.db.create_vertex(
            vid=vid,
            vertex_type=vertex_type,
            content=content,
            title=title,
            properties=properties or {},
            embedding=embedding,
            cortex_collection=cortex_collection,
            cortex_ref=cortex_ref
        )
        
        if success:
            print(f"✅ Created vertex {vid}")
            return self.db.get_vertex(vid)
        else:
            print(f"❌ Failed to create vertex {vid}")
            return None
    
    def create_concept_vertex(
        self,
        name: str,
        definition: str = None,
        context: str = None,
        related_concepts: List[str] = None
    ) -> Optional[Dict]:
        """Create a concept vertex"""
        
        # Generate vertex ID from name hash
        vid = hashlib.sha256(name.encode()).hexdigest()[:16]
        
        # Check if concept already exists
        existing = self.db.get_concept(vid)
        if existing:
            print(f"⚠️ Concept {name} already exists")
            return existing
        
        # Create vertex
        self.db.create_vertex(
            vid=vid,
            vertex_type="concept",
            content=name,
            title=name
        )
        
        # Create concept record
        self.db.create_concept(
            vertex_id=vid,
            name=name,
            definition=definition,
            context=context,
            related_concepts=related_concepts or []
        )
        
        # Return the vertex with id
        concept_vertex = self.db.get_vertex(vid)
        return concept_vertex
    
    def create_edge(self, from_vertex: str, to_vertex: str, edge_type: str, 
                   properties: Dict = None) -> bool:
        """Create an edge between two vertices"""
        return self.db.create_edge(from_vertex, to_vertex, edge_type, properties)
    
    def connect_concepts_to_document(
        self,
        document_vid: str,
        concepts: List[Dict[str, str]]
    ) -> List[Dict]:
        """Connect extracted concepts to a document vertex"""
        
        connected = []
        
        for concept_data in concepts:
            concept_name = concept_data.get('name', '')
            confidence = concept_data.get('confidence', 0.5)
            
            # Create or get concept vertex
            concept_vertex = self.db.get_vertex(concept_name[:16])
            if not concept_vertex:
                # Create new concept vertex
                created = self.create_concept_vertex(name=concept_name)
                if created:
                    concept_vertex = self.db.get_vertex(created['id']) if created.get('id') else self.db.get_vertex(concept_name[:16])
            
            if concept_vertex:
                # Get concept vertex id safely
                concept_vertex_id = concept_vertex.get('id')
                if not concept_vertex_id:
                    # Try the concept name hash
                    concept_vertex_id = hashlib.sha256(concept_name.encode()).hexdigest()[:16]
                
                if concept_vertex_id:
                    # Create relationship
                    self.db.create_edge(
                        from_vertex=document_vid,
                        to_vertex=concept_vertex_id,
                        edge_type='relates_to',
                        properties={'confidence': confidence}
                    )
                    
                    connected.append({
                        'concept': concept_name,
                        'vertex_id': concept_vertex_id,
                        'confidence': confidence
                    })
        
        print(f"✅ Connected {len(connected)} concepts to document {document_vid}")
        return connected
    
    def extract_concepts_from_text(self, text: str) -> List[Dict[str, str]]:
        """
        Extract concepts from text.
        
        Simplified version: Extracts noun phrases and key terms.
        For production, integrate with spaCy or similar NLP library.
        """
        import re
        
        # Split into sentences
        sentences = re.split(r'[.!?]', text)
        
        concepts = []
        
        # Simple keyword extraction
        # Extract capitalized words (potential names/concepts)
        capitalized_words = set()
        for sentence in sentences:
            words = sentence.strip().split()
            for word in words:
                if word[0].isupper() and len(word) > 2:
                    # Remove punctuation
                    clean_word = re.sub(r'[^\w]', '', word)
                    if clean_word:
                        capitalized_words.add(clean_word.lower())
        
        # Convert to concept format
        for word in list(capitalized_words)[:20]:  # Limit to top 20
            concepts.append({
                'name': word.title(),
                'confidence': 0.5
            })
        
        return concepts
    
    def index_cortex_document(self, doc: Dict, collection: str) -> Optional[Dict]:
        """
        Index a Cortex document into vertex engine.
        
        Args:
            doc: Document dict with 'content' key
            collection: Cortex collection name
            
        Returns:
            Created vertex dict or None
        """
        
        # Create document vertex
        content = doc.get('content', '')
        if not content:
            print("⚠️ No content in document")
            return None
        
        vertex = self.create_vertex_from_text(
            content=content,
            vertex_type="document",
            title=doc.get('title', None),
            properties=doc.get('metadata', {}),
            cortex_collection=collection,
            cortex_ref=doc.get('id', hashlib.sha256(content.encode()).hexdigest())
        )
        
        if not vertex:
            return None
        
        # Extract and connect concepts
        concepts = self.extract_concepts_from_text(content)
        self.connect_concepts_to_document(vertex['id'], concepts)
        
        # Update system meta
        current_count = int(self.db.get_system_meta('vertex_count') or '0')
        self.db.set_system_meta('vertex_count', str(current_count + 1))
        
        return vertex


# Test
if __name__ == "__main__":
    print("=== Vertex Builder Test ===")
    
    # Initialize
    db = VertexDatabase()
    embedder = LiteLLMEmbedder()
    builder = VertexBuilder(db, embedder)
    
    # Test document
    test_doc = {
        'content': 'A Large Language Model (LLM) is a type of artificial intelligence model that is trained on vast amounts of text data. LLMs can generate human-like text and perform various natural language processing tasks.',
        'title': 'Large Language Model',
        'metadata': {'source': 'wikipedia', 'category': 'AI'}
    }
    
    print("\n--- Indexing Test Document ---")
    vertex = builder.index_cortex_document(test_doc, "llm_test")
    
    if vertex:
        print(f"\n✅ Successfully created vertex:")
        print(f"   ID: {vertex['id']}")
        print(f"   Type: {vertex['type']}")
        print(f"   Title: {vertex['title']}")
        
        # Check concepts
        concepts = builder.db.get_concept(vertex['id'][:16])
        if concepts:
            print(f"   Concepts: {concepts}")
        
        # Check edges
        edges = builder.db.get_outgoing_edges(vertex['id'])
        print(f"   Edges: {len(edges)} relationships")
    
    print(f"\n📊 System Status:")
    print(f"   Vertices: {db.get_vertex_count()}")
    print(f"   Edges: {db.get_edge_count()}")
    print(f"   Concepts: {db.get_concept_count()}")
