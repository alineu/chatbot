FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install Redis server
RUN apt-get update && apt-get install -y redis-server && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY api.py /app/
COPY utils /app/utils/
COPY config /app/config/
COPY auth /app/auth/
COPY services /app/services/

RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000 6379

CMD ["sh", "-c", "redis-server --bind 0.0.0.0 & python api.py"]