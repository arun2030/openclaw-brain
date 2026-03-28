FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV OPENCLAW_HOME=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
RUN pip install --no-cache-dir fastapi uvicorn pydantic requests networkx

COPY src/vertex/ /app/vertex/

RUN mkdir -p /app/workspace /app/logs /app/data

EXPOSE 8001

CMD ["python", "-m", "uvicorn", "vertex.main:app", "--host", "0.0.0.0", "--port", "8001"]
