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

from config.constants import RAG_PROMPT, EMBEDDING_MODEL_ID, LLM_MODEL_ID
from config.logging_config import logger
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_aws.embeddings import BedrockEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from utils.faiss_manager import clear_faiss_index_folder, create_or_update_faiss_index
from utils.pdf_processor import PDFProcessor
from utils.qa_service import QAService
from utils.redis_helpers import get_user_session, save_user_session
from utils.s3_manager import S3Manager
import os

# ------------------------------- Configuration -------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load environment variables with default values
INDEX_FOLDER_PATH = os.path.join(BASE_DIR, os.getenv("INDEX_FOLDER_PATH", "model"))
AWS_REGION = os.getenv("AWS_REGION", "us-east-1") 
INDEX_FILE_NAME = os.getenv("INDEX_FILE_NAME", "pdf_qa.index")
PDF_LOCAL_FOLDER = os.path.join(BASE_DIR, os.getenv("PDF_LOCAL_FOLDER_PATH", "data"))
PDF_S3_BUCKET = os.getenv("PDF_S3_BUCKET")

# Validate required environment variables
if not PDF_S3_BUCKET:
    logger.error("Missing required environment variables. Ensure that PDF_S3_BUCKET is set.")
    raise ValueError("Missing required environment variables.") 

# ---------------------------- Initialization ---------------------------------

try:
    # Initialize AWS Bedrock embeddings
    logger.info("Initializing Bedrock embeddings model...")
    bedrock_embeddings = BedrockEmbeddings(region_name=AWS_REGION, model_id=EMBEDDING_MODEL_ID)
    
    # Initialize S3 manager and PDF processor
    s3_manager = S3Manager(PDF_S3_BUCKET)
    pdf_processor = PDFProcessor(bedrock_embeddings)

    # Clean up the FAISS index folder
    logger.info("Clearing FAISS index folder...")
    clear_faiss_index_folder(INDEX_FOLDER_PATH)

    # Download and process PDF files
    logger.info("Downloading and processing PDF files...")
    s3_manager.download_files(PDF_LOCAL_FOLDER)
    
    # Process and index the documents
    pdf_files = [os.path.join(PDF_LOCAL_FOLDER, f) for f in os.listdir(PDF_LOCAL_FOLDER) if f.endswith('.pdf')]
    processed_docs = []

    for pdf_file in pdf_files:
        saved_file_path = os.path.join(PDF_LOCAL_FOLDER, pdf_file)
        loader = PyPDFLoader(saved_file_path)
        pages = loader.load_and_split()
        logger.info(f"Total Pages in {pdf_file}: {len(pages)}")
        pages = pdf_processor.split_text(pages)
        processed_docs.extend(pages)
        os.remove(pdf_file)  # Remove processed file

    if processed_docs:
        logger.info("Creating FAISS index with processed documents...")
        create_or_update_faiss_index(processed_docs, bedrock_embeddings, INDEX_FOLDER_PATH, INDEX_FILE_NAME)
    else:
        raise RuntimeError("No valid documents were processed for FAISS indexing.")

    # Initialize QA Service with the indexed documents
    qa_service = QAService(AWS_REGION, INDEX_FOLDER_PATH, INDEX_FILE_NAME, RAG_PROMPT, EMBEDDING_MODEL_ID, LLM_MODEL_ID)

except Exception as e:
    logger.error(f"Application initialization failed: {e}")
    raise RuntimeError("Application failed to start due to initialization errors.") 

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

# @app.get("/chat", tags=["PDF Chatbot Streaming"])
# async def pdf_chat_streaming(query: str):
#     """
#     Chat endpoint to handle incoming queries and stream LLM responses.

#     Args:
#         query (str): The user's query to be processed by the chatbot.

#     Returns:
#         StreamingResponse: A stream of text data from the LLM.
#     """
#     try:
#         answer_stream = qa_service.get_titan_streaming_response(query)
#         return StreamingResponse(answer_stream, media_type="text/plain")
#     except Exception as e:
#         logger.error(f"Error in processing query: {e}")
#         raise HTTPException(status_code=500, detail="Internal server error occurred.")

@app.get("/chat", tags=["PDF Chatbot Streaming"])
async def pdf_chat_streaming(query: str, user_id: str):
    try:
        # Retrieve the user session
        user_session = get_user_session(user_id)
        
        # Generate response using the conversation history
        answer_stream = qa_service.get_titan_streaming_response(query, user_session.conversation_history)
        
        # Accumulate the full response for updating the conversation history
        response_buffer = []
        
        async def generate():
            try:
                for chunk in answer_stream:
                    logger.info(f"Received chunk: {chunk}")  # Log each chunk
                    response_buffer.append(chunk)
                    yield chunk
            except Exception as e:
                logger.error(f"Error during streaming: {e}")
                yield "An error occurred while generating the response."
        
        # Stream the response to the client
        return StreamingResponse(generate(), media_type="text/plain")
    
    except Exception as e:
        logger.error(f"Error in processing query: {e}")
        raise HTTPException(status_code=500, detail="Internal server error occurred.")
    finally:
        # Update the conversation history after streaming is complete
        if 'response_buffer' in locals():  # Check if response_buffer exists
            full_response = "".join(response_buffer)
            logger.info(f"Full response: {full_response}")  # Log the full response
            user_session.conversation_history.append({"role": "user", "content": query})
            user_session.conversation_history.append({"role": "assistant", "content": full_response})
            save_user_session(user_session)
        
# ----------------------------- Application Entry -----------------------------

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting the PDF chatbot API server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)