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

class HTTPRegenerativeMemory:
    def __init__(self):
        # Use HTTP APIs only
        self.chroma_api = 'http://localhost:8000/api/v2'
        self.litellm_url = 'http://localhost:4000/v1/chat/completions'
        self.master_key = 'sk-1d9d8aae220070ba81bbb4a2ad837b67'
    
    def check_memory_status(self):
        """Check memory system status via HTTP"""
        print(f"🧠 [{datetime.now().strftime('%H:%M:%S')}] HTTP Memory Status")
        
        # Check ChromaDB
        try:
            response = requests.get(f"{self.chroma_api}/heartbeat", timeout=10)
            if response.status_code == 200:
                print("✅ ChromaDB: Available")
                return True
            else:
                print(f"❌ ChromaDB: HTTP error {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ ChromaDB: HTTP unavailable - {e}")
            return False
    
    def basic_monitoring(self):
        """Basic monitoring loop"""
        if not self.check_memory_status():
            print("❌ HTTP Memory System startup failed")
            return
        
        print(f"👁️ [{datetime.now().strftime('%H:%M:%S')}] HTTP Memory Monitoring Started")
        
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                
                if cycle_count % 6 == 0:  # Check memory status every 30 minutes
                    if not self.check_memory_status():
                        print("⚠️ Memory system degraded")
                else:
                    print(f"👁️ [{datetime.now().strftime('%H:%M:%S')}] Memory cycle {cycle_count}")
                
                time.sleep(300)  # 5 minutes between cycles
                
            except KeyboardInterrupt:
                print("\n🛑 Stopping HTTP Memory System...")
                break
            except Exception as e:
                print(f"❌ Memory monitoring error: {e}")
                time.sleep(60)

def main():
    """Main function"""
    print("🧠 HTTP Regenerative Memory System v2.2")
    print("=" * 50)
    print("🔗 Pure HTTP API monitoring (no Python dependencies)")
    
    if not requests:
        print("❌ Requests library unavailable - cannot run")
        return
    
    system = HTTPRegenerativeMemory()
    system.basic_monitoring()

if __name__ == "__main__":
    main()