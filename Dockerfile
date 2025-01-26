# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set environment variables to prevent Python from writing .pyc files
ENV PYTHONUNBUFFERED 1
ENV PYTHONDONTWRITEBYTECODE 1
ENV AWS_REGION "us-east-1"
ENV INDEX_FOLDER_PATH "/app/model"
ENV INDEX_FILE_NAME "pdf_qa.index"
ENV PDF_S3_BUCKET "rapid-chatbot-custom-testing"
ENV PDF_LOCAL_FOLDER_PATH "/app/data"
# Set working directory inside the container
WORKDIR /app

# Copy only necessary files (excluding ignored files via .dockerignore)
COPY requirements.txt .

# Install dependencies
RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy specific directories to /app inside the container
COPY api.py /app/
COPY handler /app/handler/
COPY utils /app/utils/
COPY buildconfig /app/buildconfig/

# Expose the FastAPI port
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]