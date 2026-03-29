"""
Vertex Engine - FastAPI REST API

Start server:
    cd /Users/arun/.openclaw/workspace/vertex_engine
    uvicorn fastapi_app:app --host 0.0.0.0 --port 8001 --reload

API ends at:
    http://localhost:8001
    http://100.71.35.63:8001 (via Tailscale)
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

from database import VertexDatabase
from vertex_builder import VertexBuilder
from embedder import LiteLLMEmbedder
from cortex_linker import CortexLinker


# Pydantic Models
class VertexCreateRequest(BaseModel):
    content: str
    vertex_type: str = "document"
    title: str = None
    properties: Dict = None
    cortex_collection: str = None
    cortex_ref: str = None


class EdgeCreateRequest(BaseModel):
    from_vertex: str
    to_vertex: str
    edge_type: str = "relates_to"
    properties: Dict = None


class TraverseRequest(BaseModel):
    start_vertex: str
    depth: int = Field(2, ge=1, le=10)
    edge_type: str = None


class ReasonRequest(BaseModel):
    premises: List[str] = None
    observations: List[str] = None
    context_vertex: str = None
    method: str = "deductive"  # deductive, inductive, abductive


class HybridSearchRequest(BaseModel):
    query: str
    k: int = Field(5, ge=1, le=100)
    search_type: str = "both"  # vector, graph, both


# Initialize components
app = FastAPI(
    title="Vertex Engine API",
    description="Graph-based reasoning layer for the OpenClaw system",
    version="1.0.0"
)

db = VertexDatabase()
builder = VertexBuilder(db)
linker = CortexLinker(db)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": {
            "vertices": db.get_vertex_count(),
            "edges": db.get_edge_count(),
            "concepts": db.get_concept_count()
        },
        "embedder": {
            "model": "mxbai-embed-large:latest",
            "dimensions": 1024
        }
    }


# ==================== VERTEX OPERATIONS ====================

@app.get("/vertices")
async def list_vertices(vertex_type: str = None, limit: int = Query(10, ge=1, le=1000)):
    """List vertices with optional type filter"""
    vertices = db.get_vertices(vertex_type=vertex_type, limit=limit)
    return {"vertices": vertices, "count": len(vertices)}


@app.post("/vertices")
async def create_vertex(request: VertexCreateRequest):
    """Create a new vertex"""
    vertex = builder.index_cortex_document(
        {'content': request.content, 'title': request.title, 'metadata': request.properties},
        request.cortex_collection or "vertex_engine"
    )
    
    if vertex:
        return {"vertex": vertex, "success": True}
    else:
        raise HTTPException(status_code=400, detail="Failed to create vertex")


@app.get("/vertices/{vid}")
async def get_vertex(vid: str):
    """Get vertex by ID"""
    vertex = db.get_vertex(vid)
    if vertex:
        return {"vertex": vertex}
    else:
        raise HTTPException(status_code=404, detail=f"Vertex {vid} not found")


# ==================== EDGE OPERATIONS ====================

@app.get("/edges")
async def list_edges(edge_type: str = None):
    """List edges with optional type filter"""
    edges = db.get_edges(edge_type=edge_type)
    return {"edges": edges, "count": len(edges)}


@app.post("/edges")
async def create_edge(request: EdgeCreateRequest):
    """Create a new edge"""
    # Verify vertices exist
    from_vertex = db.get_vertex(request.from_vertex)
    to_vertex = db.get_vertex(request.to_vertex)
    
    if not from_vertex:
        raise HTTPException(status_code=404, detail=f"From vertex {request.from_vertex} not found")
    if not to_vertex:
        raise HTTPException(status_code=404, detail=f"To vertex {request.to_vertex} not found")
    
    success = db.create_edge(
        from_vertex=request.from_vertex,
        to_vertex=request.to_vertex,
        edge_type=request.edge_type,
        properties=request.properties
    )
    
    if success:
        return {"edge": {"from": request.from_vertex, "to": request.to_vertex, "type": request.edge_type}, "success": True}
    else:
        raise HTTPException(status_code=400, detail="Failed to create edge (may already exist)")


# ==================== TRAVERSAL OPERATIONS ====================

@app.post("/traverse")
async def traverse(request: TraverseRequest):
    """Traverse graph from a vertex"""
    results = db.traverse(
        start_vertex=request.start_vertex,
        depth=request.depth,
        edge_type=request.edge_type
    )
    
    return {"traversal": results, "count": len(results)}


@app.get("/vertices/{vid}/edges")
async def get_vertex_edges(vid: str):
    """Get all edges connected to a vertex"""
    outgoing = db.get_outgoing_edges(vid)
    incoming = db.get_incoming_edges(vid)
    
    return {
        "vertex_id": vid,
        "outgoing_edges": outgoing,
        "incoming_edges": incoming,
        "total": len(outgoing) + len(incoming)
    }


@app.get("/vertices/{vid}/neighbors")
async def get_neighboring_vertices(vid: str, edge_type: str = None):
    """Get vertices connected to a given vertex"""
    neighbors = db.get_connected_vertices(vid, edge_type)
    return {"vertex_id": vid, "neighbors": neighbors, "count": len(neighbors)}


# ==================== REASONING OPERATIONS ====================

@app.post("/reason")
async def reason(request: ReasonRequest):
    """
    Generate reasoning chain.
    
    Methods:
    - deductive: Top-down reasoning (premise → conclusion)
    - inductive: Bottom-up reasoning (examples → generalization)
    - abductive: Best explanation reasoning (observation → cause)
    """
    
    # Load reasoning module
    from reasoning.deductive import DeductiveReasoning
    from reasoning.inductive import InductiveReasoning
    from reasoning.abductive import AbductiveReasoning
    
    if request.method == "deductive":
        reasoner = DeductiveReasoning(db)
        premises = request.premises or []
        conclusions = reasoner.infer(premises)
        return {"method": "deductive", "premises": premises, "conclusions": conclusions}
    
    elif request.method == "inductive":
        reasoner = InductiveReasoning(db)
        examples = request.observations or []
        generalization = reasoner.infer(examples)
        return {"method": "inductive", "examples": examples, "generalization": generalization}
    
    elif request.method == "abductive":
        reasoner = AbductiveReasoning(db)
        observations = request.observations or []
        explanations = reasoner.infer(observations)
        return {"method": "abductive", "observations": observations, "explanations": explanations}
    
    else:
        raise HTTPException(status_code=400, detail=f"Unknown reasoning method: {request.method}")


# ==================== HYBRID SEARCH OPERATIONS ====================

@app.post("/hybrid-search")
async def hybrid_search(request: HybridSearchRequest):
    """Combine vector search (Cortex) with graph search (Vertex)"""
    
    results = linker.hybrid_search(
        query=request.query,
        k=request.k,
        search_type=request.search_type
    )
    
    return {"results": results, "count": len(results)}


# ==================== CORTEX INTEGRATION ====================

@app.post("/sync-cortex")
async def sync_cortex(collection: str):
    """Sync Cortex documents to Vertex Engine"""
    results = linker.sync_cortex_to_vertex(collection)
    return {"synced": len(results), "documents": results}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "fastapi_app:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
