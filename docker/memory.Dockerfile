FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV OPENCLAW_HOME=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
RUN pip install --no-cache-dir fastapi uvicorn requests sqlite3

COPY src/memory/ /app/memory/

RUN mkdir -p /app/workspace /app/logs /app/data /app/memory_db

EXPOSE 18081

CMD ["python", "memory/main.py"]
