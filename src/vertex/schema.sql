-- Vertex Engine SQLite Schema
-- Database: /Users/arun/.openclaw/workspace/vertex_engine/graph.db

-- Vertex Types:
--   document: Actual content from Cortex
--   concept: Extracted concepts/terms
--   category: Hierarchical categories
--   relationship: Relationship definitions

-- Main vertices table
CREATE TABLE IF NOT EXISTS vertices (
    id TEXT PRIMARY KEY,                    -- SHA256Hash(content)[:16]
    type TEXT NOT NULL,                     -- 'document', 'concept', 'category'
    content TEXT,                           -- Full content or concept name
    title TEXT,                             -- Optional title
    properties TEXT DEFAULT '{}',           -- JSONB properties
    embedding TEXT,                         -- JSON array of floats (1024-dim)
    cortex_collection TEXT,                 -- Reference to Cortex collection
    cortex_ref TEXT,                        -- Reference to Cortex doc ID
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Indexed for fast lookups
CREATE INDEX IF NOT EXISTS idx_vertices_type ON vertices(type);
CREATE INDEX IF NOT EXISTS idx_vertices_cortex_collection ON vertices(cortex_collection);
CREATE INDEX IF NOT EXISTS idx_vertices_title ON vertices(title);
CREATE INDEX IF NOT EXISTS idx_vertices_created_at ON vertices(created_at);

-- Edges table (directed graph)
CREATE TABLE IF NOT EXISTS edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_vertex TEXT NOT NULL,
    to_vertex TEXT NOT NULL,
    edge_type TEXT NOT NULL,                -- 'relates_to', 'causes', 'requires', etc.
    properties TEXT DEFAULT '{}',           -- JSONB properties (confidence, evidence)
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (from_vertex) REFERENCES vertices(id) ON DELETE CASCADE,
    FOREIGN KEY (to_vertex) REFERENCES vertices(id) ON DELETE CASCADE
);

-- Indexed for fast traversal
CREATE INDEX IF NOT EXISTS idx_edges_from ON edges(from_vertex);
CREATE INDEX IF NOT EXISTS idx_edges_to ON edges(to_vertex);
CREATE INDEX IF NOT EXISTS idx_edges_type ON edges(edge_type);

-- Concepts extracted from content
CREATE TABLE IF NOT EXISTS concepts (
    vertex_id TEXT PRIMARY KEY,             -- Reference to vertices.id
    name TEXT NOT NULL,                     -- Canonical concept name
    definition TEXT,                        -- Concept definition
    context TEXT,                           -- Context where concept appears
    frequency INTEGER DEFAULT 1,            -- Occurrence count
    related_concepts TEXT DEFAULT '[]',     -- JSON array of related concept IDs
    
    FOREIGN KEY (vertex_id) REFERENCES vertices(id) ON DELETE CASCADE
);

-- Relationship type definitions
CREATE TABLE IF NOT EXISTS relationship_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,              -- 'relates_to', 'causes', etc.
    description TEXT,                       -- Human-readable description
    attributes TEXT DEFAULT '[]',           -- JSON array of allowed attributes
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Insert default relationship types
INSERT OR IGNORE INTO relationship_types (name, description, attributes) VALUES
    ('relates_to', 'General semantic connection', '["confidence", "direction", "evidence"]'),
    ('causes', 'Causal relationship', '["causality_type", "strength", "temporal_order"]'),
    ('requires', 'Dependency relationship', '["necessity_level", "alternatives"]'),
    ('extends', 'Evolution/upgrade path', '["version_from", "version_to", "breaking_changes"]'),
    ('excludes', 'Mutually exclusive concepts', '["conflict_type", "resolution"]'),
    ('influenced_by', 'Historical/cultural influence', '["source_vertex", "time_period"]'),
    ('contains', 'Content containment', '["segment_start", "segment_end"]'),
    ('part_of', 'Hierarchical containment', '["order", "total_parts"]');

-- System metadata
CREATE TABLE IF NOT EXISTS system_meta (
    key TEXT PRIMARY KEY,
    value TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Initialize system metadata
INSERT OR IGNORE INTO system_meta (key, value) VALUES
    ('initialized_at', CURRENT_TIMESTAMP),
    ('schema_version', '1.0'),
    ('vertex_count', '0'),
    ('edge_count', '0');

-- Triggers for automatic timestamp updates
CREATE TRIGGER IF NOT EXISTS update_vertices_updated_at
    AFTER UPDATE ON vertices
    FOR EACH ROW
    BEGIN
        UPDATE vertices SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
    END;

CREATE TRIGGER IF NOT EXISTS update_edges_updated_at
    AFTER UPDATE ON edges
    FOR EACH ROW
    BEGIN
        UPDATE edges SET updated_at = CURRENT_TIMESTAMP WHERE id = OLD.id;
    END;
