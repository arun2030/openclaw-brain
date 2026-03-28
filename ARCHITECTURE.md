# Architectural Topology 

OpenClaw isolates individual context awareness paradigms into separate network structures within an `openclaw_mesh` Docker bridge array.

## Container Map

### 1. Cortex Engine
- **Role**: Real-time integration and sensory monitoring.
- **Port Binding**: `18080:18080`
- **Volume Binding**: `/app/workspace`
- **Dependency**: Initializes first as the edge API hook.

### 2. Vertex Engine
- **Role**: Graph evaluation reasoning platform. 
- **Port Binding**: `8001:8001`
- **Volume Binding**: `/app/workspace`, `/app/graph`
- **Dependency**: Dependent on `Cortex Engine` completion.

### 3. Regenerative Memory
- **Role**: Core memory state routing over SQLite storage.
- **Port Binding**: `18081:18081`
- **Volume Binding**: `/app/workspace`, `/app/memory_db`

### 4. Dream Engine
- **Role**: Isolated synthetic replay loops and context summarizations analyzing historic metrics.
- **Execution**: Invisible background process. Replaces earlier CRON implementations via lightweight `Python schedule` loop natively.

### 5. System-as-Brain
- **Role**: High-level distillation API integrating nodes across the network structure.
- **Execution**: Neural learning loops running on native `.schedule_pending()` loops.

### 6. ChromaDB Engine
- **Role**: Open-source, embedding database system for localized memory context.
- **Port Binding**: `8000:8000`

## Internal Data Flow
Instead of using host path directives directly matching macOS absolute directories (`/Users/arun/.openclaw`), the internal file trees all reference dynamic python evaluations mapping dynamically:
```python
workspace = Path(os.path.join(os.environ.get("OPENCLAW_HOME", "/app"), "workspace"))
```

### Safety and Upgrades
By strictly relying on Named Volumes (`openclaw_workspace`, `openclaw_memory_db`), host structures don't conflict with container instances ensuring OpenClaw can safely upgrade core binaries via `docker-compose build` without risking user memory destruction.
