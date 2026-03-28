FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV OPENCLAW_HOME=/app

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
# We will just pip install known requirements if requirements.txt isn't complete
RUN pip install --no-cache-dir fastapi uvicorn requests

COPY src/cortex/ /app/cortex/

# Ensure necessary directories exist
RUN mkdir -p /app/workspace /app/logs /app/data

EXPOSE 18080

CMD ["python", "cortex/main.py"]
