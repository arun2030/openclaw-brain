"""Test SQLite Database Operations"""

import sqlite3
from pathlib import Path


# Create database
db_path = Path(__file__).parent / "graph.db"
conn = sqlite3.connect(db_path, check_same_thread=False)
print('✅ Database connection successful')

# Create schema
schema_path = Path(__file__).parent / "schema.sql"
if schema_path.exists():
    with open(schema_path, 'r') as f:
        schema_sql = f.read()
    conn.executescript(schema_sql)
    conn.commit()
    print('✅ Schema applied')
else:
    print('❌ Schema file not found')
    exit(1)

# Test basic operations
cursor = conn.execute('SELECT name FROM sqlite_master WHERE type="table"')
tables = cursor.fetchall()
print(f'✅ Tables: {[t[0] for t in tables]}')

# Test vertex creation
# First check if test vertex already exists
cursor = conn.execute("SELECT * FROM vertices WHERE id = 'test1234'")
result = cursor.fetchone()
if result:
    print('ℹ️  Test vertex already exists')
else:
    cursor = conn.execute("""
        INSERT INTO vertices (id, type, content, title)
        VALUES ('test1234', 'document', 'Test content', 'Test Title')
    """)
    conn.commit()
    print('✅ Test vertex created')

cursor = conn.execute("SELECT * FROM vertices WHERE id = 'test1234'")
result = cursor.fetchone()
if result:
    print(f'✅ Retrieved vertex: {result}')
else:
    print('❌ No vertex found')

# Test edge creation
cursor = conn.execute("""
    INSERT INTO edges (from_vertex, to_vertex, edge_type)
    VALUES ('test1234', 'test5678', 'relates_to')
""")
conn.commit()
print('✅ Test edge created')

# Test traversal
cursor = conn.execute("""
    SELECT * FROM edges 
    WHERE from_vertex = 'test1234'
""")
edges = cursor.fetchall()
print(f'✅ Found {len(edges)} outgoing edges')

conn.close()
print('✅ Database test completed successfully')