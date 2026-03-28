import os
import re
import shutil
from pathlib import Path

SOURCE_ROOT = "/Users/arun/.openclaw"
DEST_ROOT = "/Users/arun/Antigravity Projects/Openclaw + Brain/src"

MAPPINGS = {
    # 1. Cortex Engine (using most likely http endpoint)
    "services/cortex_engine_http.py": "cortex/main.py",
    # 2. Vertex Engine
    "workspace/vertex_engine/fastapi_app.py": "vertex/main.py",
    "workspace/vertex_engine/database.py": "vertex/database.py",
    "workspace/vertex_engine/embedder.py": "vertex/embedder.py",
    "workspace/vertex_engine/vertex_builder.py": "vertex/vertex_builder.py",
    "workspace/vertex_engine/cortex_linker.py": "vertex/cortex_linker.py",
    # 3. Regenerative Memory
    "services/regenerative_memory_http.py": "memory/main.py",
    # 4. Dream Engine
    "workspace/scripts/synthetic_replay.py": "dream/synthetic_replay.py",
    # 5. System-as-Brain
    "workspace/neural_learning_loop.py": "brain/main.py",
}

def inject_import_os(content):
    if "import os" not in content:
        # Find exactly where to inject, like after the docstring or first import
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.startswith('import ') or line.startswith('from '):
                lines.insert(i, "import os")
                return '\n'.join(lines)
        # fallback
        return "import os\n" + content
    return content

def process_file(src_path, dest_path):
    print(f"Processing {src_path} -> {dest_path}")
    
    with open(src_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Step 1: Dynamic string replacement for direct quotes
    # Replace "/Users/arun/.openclaw" with os.environ.get("OPENCLAW_HOME", "/app") inside f-strings or normal strings
    # We will just do a somewhat naive replacement by matching the hardcoded path.
    # To be perfectly safe, we'll replace:
    # "/Users/arun/.openclaw..." 
    # to os.path.join(os.environ.get("OPENCLAW_HOME", "/app"), "...")
    
    # Simple strategy: replace all instances
    # Because we're parsing python code, we should replace string literals carefully.
    
    count = content.count("/Users/arun/.openclaw")
    if count > 0:
        content = inject_import_os(content)
        
        # We find string bounds containing the path
        # Simple regex to replace the absolute path prefix within quotes
        # Pattern looks for ' or " followed by /Users/arun/.openclaw
        pattern = r"(['\"])/Users/arun/\.openclaw/?(.*?)['\"]"
        
        def repl(match):
            quote = match.group(1)
            rest = match.group(2)
            if rest:
                return f'os.path.join(os.environ.get("OPENCLAW_HOME", "/app"), "{rest}")'
            else:
                return f'os.environ.get("OPENCLAW_HOME", "/app")'
                
        content = re.sub(pattern, repl, content)
        
        # Also catch Path("/Users/arun/.openclaw...")
        # Since above replaces the string inside, we just ensure it parses well
        
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    with open(dest_path, 'w', encoding='utf-8') as f:
        f.write(content)

def main():
    for src_rel, dest_rel in MAPPINGS.items():
        src_abs = os.path.join(SOURCE_ROOT, src_rel)
        dest_abs = os.path.join(DEST_ROOT, dest_rel)
        
        if os.path.exists(src_abs):
            process_file(src_abs, dest_abs)
        else:
            print(f"WARNING: Source {src_abs} not found!")

if __name__ == "__main__":
    main()
