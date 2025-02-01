# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set environment variables to prevent Python from writing .pyc files
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PDF_S3_BUCKET="rapid-chatbot-custom-testing"
ENV REDIS_HOST="localhost"
ENV REDIS_PORT=6379
# Set working directory inside the container
WORKDIR /app

# Install Redis server
RUN apt-get update && apt-get install -y redis-server && rm -rf /var/lib/apt/lists/*

# Copy only necessary files (excluding ignored files via .dockerignore)
COPY requirements.txt .

# Install dependencies
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy specific directories to /app inside the container
COPY api.py /app/
COPY utils /app/utils/
COPY config /app/config/
COPY auth /app/auth/
COPY services /app/services/

# Expose the Flask port
EXPOSE 8000 6379

# Command to run the application
CMD redis-server --daemonize yes && python api.py
