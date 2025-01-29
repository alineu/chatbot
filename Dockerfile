# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set environment variables to prevent Python from writing .pyc files
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PDF_S3_BUCKET="rapid-chatbot-custom-testing"
# Set working directory inside the container
WORKDIR /app

# Copy only necessary files (excluding ignored files via .dockerignore)
COPY requirements.txt .

# Install dependencies
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy specific directories to /app inside the container
COPY api.py /app/
COPY utils /app/utils/
COPY config /app/config/
COPY buildconfig /app/buildconfig/

# Expose the Flask port
EXPOSE 8000

# Command to run the application
CMD ["python", "api.py"]