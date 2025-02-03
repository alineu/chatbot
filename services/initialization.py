import os
from langchain_aws.embeddings import BedrockEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from utils.faiss_manager import clear_faiss_index_folder
from services.pdf_processor import PDFProcessor
from services.qa_service import QAService
from services.s3_manager import S3Manager
from config.constants import RAG_PROMPT, EMBEDDING_MODEL_ID, LLM_MODEL_ID
from config.logging_config import logger

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_FOLDER_PATH = os.path.join(
    BASE_DIR, os.getenv("INDEX_FOLDER_PATH", "model"))
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
INDEX_FILE_NAME = os.getenv("INDEX_FILE_NAME", "pdf_qa.index")
PDF_LOCAL_FOLDER = os.path.join(
    BASE_DIR, os.getenv("PDF_LOCAL_FOLDER_PATH", "data"))
PDF_S3_BUCKET = os.getenv("PDF_S3_BUCKET")

if not PDF_S3_BUCKET:
    logger.error(
        "Missing required environment variables. Ensure that PDF_S3_BUCKET is set.")
    raise ValueError("Missing required environment variables.")


def initialize_services():
    """Initializes embeddings, S3 manager, PDF processor, and QA service."""
    try:
        logger.info("Initializing Bedrock embeddings model...")
        bedrock_embeddings = BedrockEmbeddings(
            region_name=AWS_REGION, model_id=EMBEDDING_MODEL_ID)

        logger.info("Initializing S3 Manager and PDF Processor...")
        s3_manager = S3Manager(PDF_S3_BUCKET)
        pdf_processor = PDFProcessor(bedrock_embeddings)

        logger.info("Clearing FAISS index folder...")
        clear_faiss_index_folder(INDEX_FOLDER_PATH)

        logger.info("Downloading and processing PDF files...")
        s3_manager.download_files(PDF_LOCAL_FOLDER)

        pdf_files = [os.path.join(PDF_LOCAL_FOLDER, f) for f in os.listdir(
            PDF_LOCAL_FOLDER) if f.endswith('.pdf')]
        processed_docs = []

        for pdf_file in pdf_files:
            saved_file_path = os.path.join(PDF_LOCAL_FOLDER, pdf_file)
            loader = PyPDFLoader(saved_file_path)
            pages = loader.load_and_split()
            logger.info(f"Total Pages in {pdf_file}: {len(pages)}")
            pages = pdf_processor.split_text(pages)
            processed_docs.extend(pages)
            os.remove(pdf_file)

        if not processed_docs:
            raise RuntimeError(
                "No valid documents were processed for FAISS indexing.")

        qa_service = QAService(AWS_REGION, INDEX_FOLDER_PATH, INDEX_FILE_NAME,
                               processed_docs, RAG_PROMPT, EMBEDDING_MODEL_ID, LLM_MODEL_ID)
        return qa_service

    except Exception as e:
        logger.error(f"Service initialization failed: {e}")
        raise RuntimeError(
            "Application failed to start due to initialization errors.")


if not os.getenv("TESTING"):
    qa_service = initialize_services()
else:
    qa_service = None
