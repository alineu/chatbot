# **PDF Chatbot - AI-Powered Question Answering System**

This repository contains a **FastAPI-based chatbot** that allows users to ask questions based on PDF documents stored in an **AWS S3** bucket. The system processes PDF files, extracts content, generates embeddings using AWS Bedrock, and stores them in a FAISS vector store for efficient similarity search.

---

## **Features**

- 🚀 FastAPI-based REST API
- 📄 PDF file processing with automatic ingestion from AWS S3
- 🔍 FAISS-based similarity search for efficient document retrieval
- 🤖 AWS Bedrock LLM for AI-powered responses
- 🐳 Docker support for easy deployment

---

## **Getting Started**

Follow the steps below to set up and run the backend server locally or using Docker.

### **1. Prerequisites**

Ensure you have the following installed:

- [Python 3.8+](https://www.python.org/downloads/)
- [Docker](https://www.docker.com/get-started)
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/install-cliv2.html) (configured with valid credentials)
- AWS Role with full access to S3 and Bedrock. Furthermore, AWS account need to have been granted access to `amazon.titan-text-express-v1` (model) and `amazon.titan-embed-text-v1` (embeddings).

---

## **2. Backend Setup**

### **Step 1: Clone the Repository**

```bash
git clone https://github.com/Inadev-Corporation/rapid-chatbot-custom.git
cd rapid-chatbot-custom
```

### **Step 2: Create a Virtual Environment and Install Dependencies**

```bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```

### **Step 3: Set Environment Variables**

Create a `.env` file in the project root and set the required environment variables:

```ini
PDF_S3_BUCKET=your-bucket-name
INDEX_FOLDER_PATH=model
INDEX_FILE_NAME=pdf_qa.index
PDF_LOCAL_FOLDER_PATH=data
```

---

### **Step 4: Start the Server Locally**

Run the FastAPI server:

```bash
uvicorn api:app --host 0.0.0.0 --port 8003 --reload
```

After starting the server, visit:

- Swagger UI: [http://localhost:8003/docs](http://localhost:8003/docs)
- Redoc Documentation: [http://localhost:8003/redoc](http://localhost:8003/redoc)

---

## **3. Running the Application with Docker**

### **Step 1: Build the Docker Image**

```bash
docker build -t pdf-chatbot-app .
```

### **Step 2: Run the Docker Container**

Run the container with AWS credentials passed as environment variables:

```bash
docker run -p 8000:8000 \
  -e AWS_ACCESS_KEY_ID=$(aws configure get aws_access_key_id) \
  -e AWS_SECRET_ACCESS_KEY=$(aws configure get aws_secret_access_key) \
  pdf-chatbot-app
```

The API will now be accessible at [http://localhost:8000](http://localhost:8000).

---

## **4. Testing**

We use `pytest` for testing the key components of the chatbot.

### **Step 1: Install test dependencies**

```bash
pip install pytest
```

### **Step 2: Run Tests**

```bash
pytest tests/
```

---

## **5. API Endpoints**

### **1. Chat with the PDF Bot**
```
GET /chat?query=your-question
```
**Request Example:**
```bash
curl -X GET "http://localhost:8003/chat?query=What%20is%20I131%20document?"
```

**Response Example:**
```json
{
  "response": "The document discusses..."
}
```
