# OpenClaw Brain 

OpenClaw is a modular, multi-engine autonomous AI system containerized for safe, production-grade zero-touch deployments.

## Overview

This repository orchestrates five specialized micro-engines integrated seamlessly with ChromaDB. Operations are completely decoupled from host paths or operating system schedulers. Instead, OpenClaw runs independent lifecycles inside Docker using isolated environment variables and Python-level background process scheduling.

For architectural topology and internal volume definitions, refer to [ARCHITECTURE.md](./ARCHITECTURE.md).

## Quickstart

Both Windows, Linux, and macOS platforms are fully supported with zero-touch installer scripts.

> **Prerequisite:** Ensure Docker Engine and Docker Compose are installed and running. 

1. Ensure the installation execution scripts have execution permissions (if on UNIX):
   ```bash
   chmod +x install.sh
   ```
2. Execute the corresponding installer for your platform:
   - macOS / Linux: `./install.sh`
   - Windows: `.\install.ps1`

The installer will safely scaffold a `.env` file via `.env.example`, bind volumes, and start the mesh network in detached mode.

## Configuration

> [!CAUTION]
> Never commit your active `.env` file or API Keys to version control. The `.gitignore` is pre-configured to handle `.env` and `*.db` exclusions out of the box.

The deployment relies on `OPENCLAW_HOME` (defaulting to `/app` internally). If integrating your own instances of OpenAI, Anthropic, or Gemini:

1. Open `.env`
2. Define the missing API Secrets parameters:
   - `OPENAI_API_KEY=sk-...`
   - `ANTHROPIC_API_KEY=sk-...`
   - `GEMINI_API_KEY=Alza...`

When making structural changes to `.env`, a container reset is required.

## Verifying Deployment

To verify your infrastructure is running seamlessly, query the docker network directly:

### 1. Check Container Health
```bash
docker-compose ps
```
You should observe exactly **6 containers** active (1x ChromaDB and 5x OpenClaw Engines). Port mappings include:
- `18080` (Cortex)
- `8001` (Vertex)
- `18081` (Memory)

### 2. Follow Realtime Logs
```bash
docker-compose logs -f
```
Or view an isolated engine log:
```bash
docker-compose logs -f system-as-brain
```

## Rollback & Operation Hygiene

**Logging**: Standard output from engines goes strictly to Docker stdout (`docker-compose logs`). Log rotations occur naturally per Docker daemon defaults. No keys or secret parameters are printed during startup operations. 

**Rollback Strategies**: 
If an update to `src/` introduces a breaking change or container crash:
1. Revert to the last known working git commit hook:
   ```bash
   git checkout HEAD~1
   ```
2. Forcibly rebuild and replace the failed containers without losing your databases:
   ```bash
   docker-compose up -d --build --force-recreate
   ```

**Data Persistence**: Because of dynamic bindings, executing `docker-compose down` removes the engines but permanently retains all SQLite databases and ChromaDB graphs unless you supply the `-v` destruction flag manually.
