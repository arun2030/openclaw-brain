"""Cortex Visualization Bridge - Connect Cortex API to Visualization System."""

import sys
sys.path.insert(0, '/Users/arun/.openclaw/workspace')

from visualization.config import config, apply_global_defaults


class CortexVisualBridge:
    """Bridge between Cortex API and Visualization System."""
    
    def __init__(self, cortex_url: str = 'http://192.168.0.237:18080'):
        """Initialize Cortex bridge."""
        apply_global_defaults()
        self.cortex_url = cortex_url
        self.config = config
    
    def get_cortex_health(self) -> dict:
        """Get Cortex API health status."""
        import requests
        try:
            response = requests.get(f"{self.cortex_url}/health", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {'status': 'unavailable', 'error': str(e)}
    
    def get_cortex_query_stats(self) -> dict:
        """Get query statistics from Cortex."""
        import requests
        try:
            response = requests.get(f"{self.cortex_url}/stats", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_cortex_graph_topology(self) -> dict:
        """Get graph topology from Cortex."""
        import requests
        try:
            response = requests.get(f"{self.cortex_url}/graph/topology", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def generate_cortex_health_gauge(self, health: dict, output_path: str = None):
        """Generate health gauge visualization from Cortex data."""
        import matplotlib.pyplot as plt
        
        if not output_path:
            output_path = self.config.get_output_path('cortex_health_gauge.png', 'vertex_reports')
        
        try:
            fig, ax = plt.subplots(1, 1, figsize=(8, 6))
            ax.axis('off')
            ax.set_aspect('equal')
            
            status = health.get('status', 'unknown')
            color = self.config.colors['success'] if status == 'operational' else \
                   self.config.colors['warning'] if status == 'degraded' else \
                   self.config.colors['danger']
            
            center = (0.5, 0.5)
            ax.add_patch(plt.Circle(center, 0.5, color='lightgray', alpha=0.5))
            ax.add_patch(plt.Circle(center, 0.5, color=color, alpha=0.8, clip_on=False))
            ax.text(center[0], center[1], f'{status.upper()}', ha='center', 
                   va='center', fontsize=24, fontweight='bold', color=color)
            
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"✅ Saved: {output_path}")
            return output_path
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def generate_cortex_graph_visual(self, graph_data: dict, output_path: str = None):
        """Generate graph topology visualization."""
        import matplotlib.pyplot as plt
        
        if not output_path:
            output_path = self.config.get_output_path('cortex_graph.png', 'vertex_reports')
        
        try:
            vertices = graph_data.get('vertices', 0)
            edges = graph_data.get('edges', 0)
            concepts = graph_data.get('concepts', 0)
            
            fig, ax = plt.subplots(1, 1, figsize=(10, 8))
            categories = ['Vertices', 'Edges', 'Concepts']
            values = [vertices, edges, concepts]
            
            bars = ax.bar(categories, values, color=[
                self.config.colors['primary'],
                self.config.colors['success'],
                self.config.colors['warning']
            ], edgecolor='black', alpha=0.8)
            
            ax.set_ylabel('Count')
            ax.set_title('Cortex Graph Topology')
            ax.grid(True, alpha=0.3, axis='y')
            
            for bar, value in zip(bars, values):
                ax.annotate(f'{value}', xy=(bar.get_x() + bar.get_width()/2, value),
                           xytext=(0, 3), textcoords="offset points", ha='center')
            
            plt.savefig(output_path, dpi=150, bbox_inches='tight')
            plt.close()
            print(f"✅ Saved: {output_path}")
            return output_path
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def generate_cortex_insights(self, output_dir: str = None):
        """Generate complete Cortex insights report."""
        print("📊 Generating Cortex Insights...")
        output_dir = output_dir or self.config.output_dirs['vertex_reports']
        
        health = self.get_cortex_health()
        stats = self.get_cortex_query_stats()
        graph = self.get_cortex_graph_topology()
        
        print(f"Health: {health.get('status', 'unknown')}")
        print(f"Graph: {graph.get('vertices', 0)} vertices, {graph.get('edges', 0)} edges")
        
        return {'health': health, 'stats': stats, 'graph': graph}


if __name__ == '__main__':
    bridge = CortexVisualBridge()
    report = bridge.generate_cortex_insights()
    print("Cortex Insights Complete!")
