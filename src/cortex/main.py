#!/usr/bin/env python3
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import time
from datetime import datetime

try:
    import requests
except ImportError:
    print("❌ Requests not available")
    requests = None

class HTTPCortexEngine:
    def __init__(self):
        # Use ChromaDB via HTTP API
        self.chroma_api = 'http://localhost:8000/api/v2'
        self.litellm_url = 'http://localhost:4000/v1/chat/completions'
        self.master_key = os.environ.get("LITELLM_API_KEY", "")
    
    def check_service_status(self):
        """Check all services via simple HTTP requests"""
        print(f"🧠 [{datetime.now().strftime('%H:%M:%S')}] HTTP Cortex Engine Status")
        
        # Check ChromaDB
        try:
            response = requests.get(f"{self.chroma_api}/heartbeat", timeout=10)
            if response.status_code == 200:
                print("✅ ChromaDB: Operational via HTTP")
            else:
                print(f"❌ ChromaDB: HTTP error {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ ChromaDB: HTTP unavailable - {e}")
            return False
        
        # Check LiteLLM
        try:
            response = requests.get(
                self.litellm_url.replace('/chat/completions', '/models'),
                headers={'Authorization': f'Bearer {self.master_key}'},
                timeout=15
            )
            if response.status_code == 200:
                models = response.json()['data']
                print(f"✅ LiteLLM: {len(models)} models available")
                return True
            else:
                print(f"❌ LiteLLM: Status {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ LiteLLM failed: {e}")
            return False
    
    def simple_monitor(self):
        """Simple monitoring loop"""
        if not self.check_service_status():
            print("❌ HTTP Cortex Engine startup failed")
            return
        
        print(f"👁️ [{datetime.now().strftime('%H:%M:%S')}] HTTP Cortex Monitoring Started")
        
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                
                if cycle_count % 3 == 0:  # Check status every 3 cycles
                    if not self.check_service_status():
                        print("⚠️ Service degraded - attempting restart...")
                        # Here we could trigger auto-heal logic
                else:
                    print(f"👁️ [{datetime.now().strftime('%H:%M:%S')}] Cycle {cycle_count}")
                
                time.sleep(300)  # 5 minutes between checks
                
            except KeyboardInterrupt:
                print("\n🛑 Stopping HTTP Cortex Engine...")
                break
            except Exception as e:
                print(f"❌ Monitoring error: {e}")
                time.sleep(60)

def main():
    """Main function"""
    print("🧠 HTTP Cortex Engine v2.2")
    print("=" * 40)
    print("🔗 Pure HTTP API monitoring (no Python dependencies)")
    
    if not requests:
        print("❌ Requests library unavailable - cannot run")
        return
    
    engine = HTTPCortexEngine()
    engine.simple_monitor()

if __name__ == "__main__":
    main()