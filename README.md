# Rapid Chatbot API

This is a Flask-based chatbot API that integrates with AWS services to provide real-time responses based on a knowledge base of PDF documents stored in Amazon S3. The application includes:

- Retrieval-Augmented Generation (RAG) to enhance response quality.
- FAISS for vector-based similarity search.
- Redis for session management.
- Keycloak for authentication and authorization.
- Flask-Limiter for rate limiting.
- Docker for containerization.

---

## **API Endpoints**

### **Private Routes**
These endpoints require an authentication token and role validation.

#### `GET /chat`
Handles incoming user queries and streams responses from the chatbot.

**Request Parameters:**
| Parameter | Type   | Required | Description |
|-----------|--------|----------|-------------|
| `query`   | string | Yes      | User query input. |
| `user_id` | string | Yes      | Unique identifier for session tracking. |

**Example:**
```sh
curl --location 'http://127.0.0.1:8000/chat?query=What is Form I-131?&user_id=123' \
--header 'Authorization: Bearer VALID_TOKEN'
```

**Unauthorized Request:**
```sh
curl --location 'http://127.0.0.1:8000/chat?query=What is Form I-131?&user_id=123' \
--header 'Authorization: Bearer INVALID_TOKEN'
```
_Response: 401 Unauthorized_


## **Folder Structure**

| Folder/File | Description |
|-------------|-------------|
| `auth` | Contains Keycloak integration and authentication decorators. |
| `config` | Configuration files for logging, environment variables, and constants. |
| `services` | Core service implementations, including chatbot logic and FAISS indexing. |
| `utils` | Utility functions including PDF processing, Redis helpers, and API integrations. |
| `tests` | Unit and integration tests. |
| `Dockerfile` | Containerization setup. |
| `requirements.txt` | List of dependencies. |
| `README.md` | Documentation for the project. |
| `Jenkinsfile` | CI/CD pipeline configuration. |
| `k8s-deployment.yaml` | Kubernetes deployment configuration. |

---

## **Installation**

### **Clone the Repository**
```sh
git clone git@github.com:Inadev-Corporation/rapid-chatbot-custom.git && cd rapid-chatbot-custom
```

### **Install Dependencies**
```sh
pip install -r requirements.txt
```

---

## **Local Development Setup**

### **Step 1: Keycloak Authentication Setup**

#### **Option 1: Local Keycloak Setup**
```sh
docker run -p 8080:8080 -e KEYCLOAK_ADMIN=admin -e KEYCLOAK_ADMIN_PASSWORD=admin quay.io/keycloak/keycloak:24.0.5 start-dev
```

Create a realm, client, and users to manage authentication.

#### **Option 2: Using a Deployed Keycloak Instance**
Use the Keycloak details of the deployed environment.

### **Step 2: Configure Environment Variables**
Create a `.env` file and update with:

```ini
KEYCLOAK_SERVER_URL=http://localhost:8080/
KEYCLOAK_REALM=rapid
KEYCLOAK_CLIENT_ID=chatbot-client
KEYCLOAK_VERIFY=True
REDIS_HOST=localhost
REDIS_PORT=6379
AWS_REGION=us-east-1
PDF_S3_BUCKET=<s3 bucket url for knowledge base documents>
```

### **Step 3: Run the Application**

#### **Option 1: Using Python**
```sh
python api.py
```
and in another terminal
```sh
redis-server
```

#### **Option 2: Using Docker**
```sh
docker build -t flask-chatbot-api -f Dockerfile .
docker run -p 8000:8000 -p 6379:6379  \
  -e AWS_ACCESS_KEY_ID=$(aws configure get aws_access_key_id) \
  -e AWS_SECRET_ACCESS_KEY=$(aws configure get aws_secret_access_key) \
  -e KEYCLOAK_SERVER_URL="https://rapid-cc2-keycloak.inadevus.com/auth/" \
  -e KEYCLOAK_REALM="ceebit" \
  -e KEYCLOAK_CLIENT_ID="rapid-ui-development" \
  -e KEYCLOAK_VERIFY=True \
  rapid-chatbot-app
```

---

## **Guidelines for Developers**

### **Branching Strategy**
Always branch out from `main` before starting a new feature.

### **Version Update**
Ensure that `env.build_version` is updated in `parameters.groovy` for tracking deployments.

### **Code Coverage & Testing**
Run tests and generate coverage reports:
```sh
pytest --cov-report=term-missing --cov=. --cov-report=xml --junitxml=result.xml
```

For SonarQube integration:
```sh
sonar-scanner -Dsonar.projectKey=flask-chatbot -Dsonar.python.coverage.reportPaths=coverage.xml
```
