# **PDF Chatbot - AI-Powered Question Answering System**

This repository contains a **FastAPI-based chatbot** that allows users to ask questions based on PDF documents stored in an **AWS S3** bucket. The system processes PDF files, extracts content, generates embeddings using AWS Bedrock, and stores them in a FAISS vector store for efficient similarity search.

---

## **Features**

- 🚀 Flask for REST API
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
- AWS Role with full access to S3 and Bedrock. Furthermore, AWS account need to have been granted access to `amazon.titan-text-express-v1` (model) and `amazon.titan-embed-text-v1` (embeddings) (Reach out to @ali-inadev for temp credentials for testing).
- redis (`brew install redis`)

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
PDF_S3_BUCKET="rapid-chatbot-custom-testing"
INDEX_FOLDER_PATH="model"
INDEX_FILE_NAME="pdf_qa.index"
PDF_LOCAL_FOLDER_PATH="data"
```

---

### **Step 4: Start the Server Locally**

Run the FastAPI server:

```bash
python api.py
```
Flask will start on http://0.0.0.0:8000
---

## **3. Running the Application with Docker**

### **Step 1: Build the Docker Image**

```bash
docker build -t pdf-chatbot-app .
```

### **Step 2: Run the Docker Container**

Run the container with AWS credentials passed as environment variables:

```bash
docker run -p 8000:8000 -p 6379:6379  \
  -e AWS_ACCESS_KEY_ID=$(aws configure get aws_access_key_id) \
  -e AWS_SECRET_ACCESS_KEY=$(aws configure get aws_secret_access_key) \
  -e KEYCLOAK_SERVER_URL="https://rapid-cc2-keycloak.inadevus.com/auth/" \
  -e KEYCLOAK_REALM="ceebit" \
  -e KEYCLOAK_CLIENT_ID="rapid-ui-development" \
  -e KEYCLOAK_VERIFY=True \
  rapid-chatbot-app
```

The API will now be accessible at [http://localhost:8000](http://localhost:8000).

---

## **4. Testing**

We use `pytest` for testing the key components of the chatbot.

```bash
pytest --cov-report=term-missing --cov=. --cov-report=xml --junitxml=result.xml --cov-config=.coveragerc.ini
```

---

## **5. API Endpoints**

### **1. Chat with the PDF Bot**
```
GET /chat?query=your-question
```
**Request Example:**
```bash
curl -X --no-buffer GET "http://localhost:8000/chat?query=What%20is%20I131%20document?&user_id=1"
```

**Response Example:**
```json
{
  "response": "The document discusses..."
}
```
