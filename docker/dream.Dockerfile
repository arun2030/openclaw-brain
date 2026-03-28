FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV OPENCLAW_HOME=/app

WORKDIR /app

# Dream state requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt || true
RUN pip install --no-cache-dir schedule requests

COPY src/dream/ /app/dream/

RUN mkdir -p /app/workspace /app/logs /app/data

CMD ["python", "dream/scheduler.py"]
