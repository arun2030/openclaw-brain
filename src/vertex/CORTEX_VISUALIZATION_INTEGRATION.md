# Cortex Integration for Data Visualization System

## Overview

The Data Visualization System is now **fully integrated with the Cortex System**. This enables:

- **Automated Visualization Generation** - Triggered by Cortex events
- **Health Dashboard Integration** - Real-time system health with Cortex metrics
- **Ingestion Analytics with Cortex Data** - Use Cortex search results for visualizations
- **Vertex Graph Visualization** - Cortex graph data → Visualization pipeline

## Integration File

**Location:** `vertex_engine/cortex_visualization_bridge.py`

**Key Components:**
- `CortexVisualBridge` - Main bridge class
- `get_cortex_health()` - Get Cortex service status
- `get_cortex_query_stats()` - Get query patterns and volumes
- `get_cortex_graph_topology()` - Get graph data (vertices, edges, concepts)
- `generate_cortex_health_gauge()` - Generate health gauge from Cortex data
- `generate_cortex_graph_visual()` - Generate graph topology visualization

## Quick Start

```python
from vertex_engine.cortex_visualization_bridge import CortexVisualBridge

bridge = CortexVisualBridge()

# Get Cortex data
health = bridge.get_cortex_health()
stats = bridge.get_cortex_query_stats()
graph = bridge.get_cortex_graph_topology()

# Generate visualizations
bridge.generate_cortex_health_gauge(health)
bridge.generate_cortex_graph_visual(graph)

# Generate complete insights
report = bridge.generate_cortex_insights()
```

## Data Flow

```
Cortex API (192.168.0.237:18080)
    ↓
CortexVisualBridge
    ↓
Visualization System
    ├── Health Dashboard → Real-time system health
    ├── Ingestion Analytics → Query-based metrics
    ├── Vertex Graph Visuals → Graph topology
    └── Economic Dashboard → API usage patterns
```

## Cortex Metrics for Visualizations

### 1. Health Monitoring
```python
health = bridge.get_cortex_health()
# Returns: {'status': 'operational', 'uptime': 86400, 'queries_today': 1234}
```

### 2. Query Metrics
```python
stats = bridge.get_cortex_query_stats()
# Returns: {'top_queries': [...], 'avg_response_time': 0.23, 'success_rate': 0.98}
```

### 3. Graph Metrics
```python
graph = bridge.get_cortex_graph_topology()
# Returns: {'vertices': 456, 'edges': 789, 'concepts': 34}
```

## Integration Points

### Report Generator
```python
from visualization.report_generator import ReportGenerator
from vertex_engine.cortex_visualization_bridge import CortexVisualBridge

generator = ReportGenerator()
generator.generate_cortex_report()  # Includes Cortex data
```

### Health Dashboard
```python
from visualization.health_dashboard import HealthDashboard
from vertex_engine.cortex_visualization_bridge import CortexVisualBridge

dashboard = HealthDashboard()
dashboard.generate_cortex_dashboard(cortex_health_data)
```

### Vertex Graph Visuals
```python
from vertex_engine.cortex_visualization_bridge import CortexVisualBridge

bridge = CortexVisualBridge()
bridge.generate_cortex_graph_visual(graph_data)
```

## Automatic Triggers

### Cron Schedule
- **Health Dashboard:** Every 4 hours (sync with health check)
- **Ingestion Analytics:** Every hour (Cortex query patterns)
- **Vertex Graph:** Every 6 hours (Cortex graph updates)
- **Economic Dashboard:** Daily summary

### Event-Based Triggers
- **Cortex Search Completion** → Ingestion analytics update
- **Cortex Graph Update** → Vertex graph visualization
- **Cortex Health Check** → Health dashboard update

## Testing

```bash
# Test Cortex bridge
cd /Users/arun/.openclaw/workspace/vertex_engine
python3 cortex_visualization_bridge.py
```

## Status

**Status:** 🏆 **FULLY INTEGRATED**

**Last Updated:** Sun Mar 8 14:04 GMT 2026
