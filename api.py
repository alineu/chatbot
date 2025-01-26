"""
PDF Chatbot Application

This FastAPI-based application serves as a chatbot interface for querying 
information from a knowledge base of PDF documents stored in Amazon S3. 

The app handles:
- Downloading PDF files from S3
- Processing PDF files (splitting, cleaning, and indexing using FAISS)
- Exposing an API endpoint to stream responses from a Titan-based LLM model.

Modules Used:
    - FastAPI: Web framework to expose the API
    - LangChain: Document processing and text splitting
    - FAISS: Vector storage for similarity search
    - Boto3: AWS S3 integration
    - Logging: For application logging

Version: 1.0.0
"""

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import os
from utils.qa_service import QAService
from utils.faiss_manager import clear_faiss_index_folder, download_and_process_files
from utils.s3_manager import S3Manager
from utils.pdf_processor import PDFProcessor
from config.logging_config import logger

# ------------------------------- Configuration -------------------------------

# Set base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load environment variables with default values
index_folder_path = os.path.join(BASE_DIR, os.getenv("INDEX_FOLDER_PATH", "model"))
region_name = os.getenv("AWS_REGION", "us-east-1") 
index_file_name = os.getenv("INDEX_FILE_NAME", "pdf_qa.index")
local_pdf_folder = os.path.join(BASE_DIR, os.getenv("PDF_LOCAL_FOLDER_PATH", "data"))
bucket_name = os.getenv("PDF_S3_BUCKET")

# Validate required environment variables
if not bucket_name:
    logger.error("Missing required environment variables. Ensure that PDF_S3_BUCKET is set.")
    raise ValueError("Missing required environment variables.") 

# ---------------------------- Initialization ---------------------------------

# Initialize S3 manager and PDF processor
s3_manager = S3Manager(local_pdf_folder)
pdf_processor = PDFProcessor(region_name, index_folder_path, index_file_name)

# Clean up any leftover FAISS index files before processing new data
logger.info("Cleaning Faiss index folder...")
clear_faiss_index_folder(index_folder_path) 

# Download and process PDF files from S3 bucket
download_success = False
if download_and_process_files(s3_manager, pdf_processor):
    logger.info("PDF files successfully downloaded and indexed.")
    download_success = True
else:
    logger.error("Error during PDF processing. Check logs for details.")

# Initialize QA Service (if download was successful)
if download_success:
    qa_service = QAService(region_name, index_folder_path, index_file_name)
else:
    raise RuntimeError("Failed to initialize the QA Service due to processing issues.")

# ------------------------------- FastAPI App ---------------------------------

app = FastAPI(
    title="PDF Chatbot",
    description="An AI chatbot that answers questions based on PDF content stored in S3.",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/",  # Swagger documentation at root
    redoc_url=None,
)

# ----------------------------- Middleware Setup -----------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (should be restricted in production)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# ----------------------------- API Endpoints ---------------------------------

@app.get("/chat", tags=["PDF Chatbot Streaming"])
async def pdf_chat_streaming(query: str):
    """
    Chat endpoint to handle incoming queries and stream LLM responses.

    Args:
        query (str): The user's query to be processed by the chatbot.

    Returns:
        StreamingResponse: A stream of text data from the LLM.
    """
    answer_stream = qa_service.get_titan_streaming_response(query)   
    return StreamingResponse(answer_stream, media_type="text/plain")

# ----------------------------- Application Entry -----------------------------

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting the PDF chatbot API server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)



