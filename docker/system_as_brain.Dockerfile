FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV OPENCLAW_HOME=/app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
RUN pip install --no-cache-dir schedule requests chromadb

COPY src/brain/ /app/brain/

RUN mkdir -p /app/workspace /app/logs /app/data

CMD ["python", "brain/scheduler.py"]
