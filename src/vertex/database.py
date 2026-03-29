"""SQLite database connection and utilities for Vertex Engine"""

import sys
import os
import sqlite3
import json
import hashlib
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime

# Add vertex_engine directory to path
vertex_engine_dir = Path(__file__).parent
sys.path.insert(0, str(vertex_engine_dir))


class VertexDatabase:
    """SQLite database wrapper for Vertex Engine"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or str(Path(__file__).parent / "graph.db")
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_tables()
    
    def _init_tables(self):
        """Create tables from schema.sql if not exists"""
        schema_path = Path(__file__).parent / "schema.sql"
        if schema_path.exists():
            with open(schema_path, 'r') as f:
                schema_sql = f.read()
            self.conn.executescript(schema_sql)
            self.conn.commit()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    # ==================== VERTEX OPERATIONS ====================
    
    def create_vertex(
        self,
        vid: str,
        vertex_type: str,
        content: str = None,
        title: str = None,
        properties: Dict = None,
        embedding: List[float] = None,
        cortex_collection: str = None,
        cortex_ref: str = None
    ) -> bool:
        """Create a new vertex"""
        try:
            props_json = json.dumps(properties or {})
            embed_json = json.dumps(embedding) if embedding else None
            
            self.conn.execute("""
                INSERT INTO vertices (id, type, content, title, properties, 
                                     embedding, cortex_collection, cortex_ref)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (vid, vertex_type, content, title, props_json, embed_json,
                  cortex_collection, cortex_ref))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            # Vertex already exists
            return False
    
    def get_vertex(self, vid: str) -> Optional[Dict]:
        """Get vertex by ID"""
        cursor = self.conn.execute("SELECT * FROM vertices WHERE id = ?", (vid,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def get_vertices(self, vertex_type: str = None, limit: int = None) -> List[Dict]:
        """Get vertices with optional type filter"""
        if vertex_type:
            query = "SELECT * FROM vertices WHERE type = ?"
            params = (vertex_type,)
        else:
            query = "SELECT * FROM vertices"
            params = ()
        
        if limit:
            query += " LIMIT ?"
            params += (limit,)

        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def update_vertex(
        self,
        vid: str,
        content: str = None,
        title: str = None,
        properties: Dict = None,
        embedding: List[float] = None
    ) -> bool:
        """Update an existing vertex"""
        updates = []
        params = []
        
        if content is not None:
            updates.append("content = ?")
            params.append(content)
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if properties is not None:
            updates.append("properties = ?")
            params.append(json.dumps(properties))
        if embedding is not None:
            updates.append("embedding = ?")
            params.append(json.dumps(embedding))
        
        if not updates:
            return False
        
        params.append(vid)
        query = f"UPDATE vertices SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        self.conn.execute(query, params)
        self.conn.commit()
        return True
    
    def delete_vertex(self, vid: str) -> int:
        """Delete a vertex and its edges (cascading)"""
        cursor = self.conn.execute(
            "DELETE FROM vertices WHERE id = ?",
            (vid,)
        )
        self.conn.commit()
        return cursor.rowcount
    
    # ==================== EDGE OPERATIONS ====================
    
    def create_edge(
        self,
        from_vertex: str,
        to_vertex: str,
        edge_type: str,
        properties: Dict = None
    ) -> bool:
        """Create a new edge"""
        try:
            props_json = json.dumps(properties or {})
            self.conn.execute("""
                INSERT INTO edges (from_vertex, to_vertex, edge_type, properties)
                VALUES (?, ?, ?, ?)
            """, (from_vertex, to_vertex, edge_type, props_json))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_edges(self, vertex_id: str = None, edge_type: str = None) -> List[Dict]:
        """Get edges with optional filters"""
        if vertex_id and edge_type:
            query = """
                SELECT * FROM edges 
                WHERE from_vertex = ? AND edge_type = ?
                UNION
                SELECT * FROM edges 
                WHERE to_vertex = ? AND edge_type = ?
            """
            params = (vertex_id, edge_type, vertex_id, edge_type)
        elif vertex_id:
            query = """
                SELECT * FROM edges 
                WHERE from_vertex = ? OR to_vertex = ?
            """
            params = (vertex_id, vertex_id)
        elif edge_type:
            query = "SELECT * FROM edges WHERE edge_type = ?"
            params = (edge_type,)
        else:
            query = "SELECT * FROM edges"
            params = ()
        
        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_outgoing_edges(self, vertex_id: str) -> List[Dict]:
        """Get all outgoing edges from a vertex"""
        cursor = self.conn.execute(
            "SELECT * FROM edges WHERE from_vertex = ?",
            (vertex_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_incoming_edges(self, vertex_id: str) -> List[Dict]:
        """Get all incoming edges to a vertex"""
        cursor = self.conn.execute(
            "SELECT * FROM edges WHERE to_vertex = ?",
            (vertex_id,)
        )
        return [dict(row) for row in cursor.fetchall()]
    
    def get_connected_vertices(
        self,
        vertex_id: str,
        edge_type: str = None
    ) -> List[Dict]:
        """Get all vertices connected to a given vertex"""
        if edge_type:
            query = """
                SELECT v.* FROM vertices v
                JOIN edges e ON v.id = e.to_vertex
                WHERE e.from_vertex = ? AND e.edge_type = ?
                UNION
                SELECT v.* FROM vertices v
                JOIN edges e ON v.id = e.from_vertex
                WHERE e.to_vertex = ? AND e.edge_type = ?
            """
            params = (vertex_id, edge_type, vertex_id, edge_type)
        else:
            query = """
                SELECT v.* FROM vertices v
                JOIN edges e ON v.id = e.to_vertex
                WHERE e.from_vertex = ?
                UNION
                SELECT v.* FROM vertices v
                JOIN edges e ON v.id = e.from_vertex
                WHERE e.to_vertex = ?
            """
            params = (vertex_id, vertex_id)
        
        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    # ==================== TRAVERSAL OPERATIONS ====================
    
    def traverse(
        self,
        start_vertex: str,
        depth: int = 1,
        edge_type: str = None,
        visited: set = None,
        path: list = None
    ) -> List[Dict]:
        """Breadth-first traversal from a vertex"""
        if visited is None:
            visited = set()
        if path is None:
            path = []
        
        if depth < 0:
            return []
        
        if start_vertex in visited:
            return []
        
        visited.add(start_vertex)
        
        results = []
        
        # Get connected vertices
        connected = self.get_connected_vertices(start_vertex, edge_type)
        
        for vertex in connected:
            edge_info = self._get_edge_info(start_vertex, vertex['id'], edge_type)
            
            result = {
                'vertex': vertex,
                'path': path + [{'from': start_vertex, 'to': vertex['id'], 'edge': edge_info}]
            }
            results.append(result)
            
            # Recursive traversal for deeper levels
            if depth > 1:
                deeper_results = self.traverse(
                    vertex['id'],
                    depth - 1,
                    edge_type,
                    visited.copy(),
                    result['path']
                )
                results.extend(deeper_results)
        
        return results
    
    def _get_edge_info(self, from_vid: str, to_vid: str, edge_type: str = None) -> Optional[Dict]:
        """Get edge information between two vertices"""
        if edge_type:
            query = """
                SELECT * FROM edges 
                WHERE from_vertex = ? AND to_vertex = ? AND edge_type = ?
            """
            params = (from_vid, to_vid, edge_type)
        else:
            query = """
                SELECT * FROM edges 
                WHERE from_vertex = ? AND to_vertex = ?
            """
            params = (from_vid, to_vid)
        
        cursor = self.conn.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    # ==================== CONCEPT OPERATIONS ====================
    
    def create_concept(self, vertex_id: str, name: str, definition: str = None,
                       context: str = None, related_concepts: List[str] = None) -> bool:
        """Create a concept associated with a vertex"""
        try:
            related_json = json.dumps(related_concepts or [])
            self.conn.execute("""
                INSERT INTO concepts (vertex_id, name, definition, context, related_concepts)
                VALUES (?, ?, ?, ?, ?)
            """, (vertex_id, name, definition, context, related_json))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_concept(self, vertex_id: str) -> Optional[Dict]:
        """Get concept by vertex ID"""
        cursor = self.conn.execute(
            "SELECT * FROM concepts WHERE vertex_id = ?",
            (vertex_id,)
        )
        row = cursor.fetchone()
        if row:
            result = dict(row)
            result['related_concepts'] = json.loads(result['related_concepts'])
            return result
        return None
    
    # ==================== SYSTEM OPERATIONS ====================
    
    def get_system_meta(self, key: str) -> Optional[str]:
        """Get system metadata value"""
        cursor = self.conn.execute(
            "SELECT value FROM system_meta WHERE key = ?",
            (key,)
        )
        row = cursor.fetchone()
        return row['value'] if row else None
    
    def set_system_meta(self, key: str, value: str):
        """Set system metadata value"""
        self.conn.execute("""
            INSERT INTO system_meta (key, value)
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = CURRENT_TIMESTAMP
        """, (key, value, value))
        self.conn.commit()
    
    # ==================== UTILITY OPERATIONS ====================
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute raw SQL query"""
        cursor = self.conn.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_vertex_count(self) -> int:
        """Get total vertex count"""
        cursor = self.conn.execute("SELECT COUNT(*) as count FROM vertices")
        return cursor.fetchone()['count']
    
    def get_edge_count(self) -> int:
        """Get total edge count"""
        cursor = self.conn.execute("SELECT COUNT(*) as count FROM edges")
        return cursor.fetchone()['count']
    
    def get_concept_count(self) -> int:
        """Get total concept count"""
        cursor = self.conn.execute("SELECT COUNT(*) as count FROM concepts")
        return cursor.fetchone()['count']
