import shutil
import os
from config.logging_config import logger
from utils.pdf_processor import PDFProcessor
from utils.s3_manager import S3Manager
from langchain_community.document_loaders import PyPDFLoader


def download_and_process_files(s3_manager: S3Manager, pdf_processor: PDFProcessor):
    """
    Downloads PDF files from the S3 bucket, processes them, and updates the FAISS index.

    Steps:
    1. Fetch PDF files from the configured S3 bucket.
    2. Load and split the PDF content.
    3. Process the extracted text and update the FAISS index.
    4. Remove processed PDF files from local storage.

    Args:
        s3_manager (S3Manager): Instance of the S3Manager to handle S3 operations.
        pdf_processor (PDFProcessor): Instance of the PDFProcessor to process PDFs.

    Returns:
        bool: True if processing is successful, False otherwise.
    """
    try:
        logger.info("Fetching knowledge base PDFs from S3...")
        s3_manager.download_s3_pdf_files()
    except Exception as e:
        logger.error(f"Error in downloading files: {e}")
        return False

    all_documents = []
    pdf_files = [f for f in os.listdir(s3_manager.local_pdf_folder) if f.endswith('.pdf')]
   
    for pdf_file in pdf_files:
        saved_file_path = os.path.join(s3_manager.local_pdf_folder, pdf_file)
        loader = PyPDFLoader(saved_file_path)
        try:
            pages = loader.load_and_split()
            logger.info(f"Total Pages in {pdf_file}: {len(pages)}")                
            documents = pdf_processor.split_text(pages)
            all_documents.extend(documents)
        except Exception as e:
            logger.error(f"Error loading or processing {pdf_file}: {e}")
            return False

    try:
        result = pdf_processor.create_or_update_vector_store(all_documents)
        for file in pdf_files:
            file_path = os.path.join(s3_manager.local_pdf_folder, file)              
            os.remove(file_path)
            logger.info(f"{file_path} file has been removed.")               
        
    except Exception as e:
        logger.error(f"Error in creating or updating vector store: {e}")
        return False
    
    return result

def clear_faiss_index_folder(folder_path: str):
    """
    Ensures the FAISS index folder is empty by deleting all contents.
    If the folder does not exist, it will be created.
    """
    try:
        if os.path.exists(folder_path):
            # Delete all files and subdirectories in the folder
            shutil.rmtree(folder_path)
            logger.info(f"Cleared FAISS index folder: {folder_path}")

        # Recreate an empty folder
        os.makedirs(folder_path, exist_ok=True)
        logger.info(f"FAISS index folder ready: {folder_path}")

    except Exception as e:
        logger.error(f"Error clearing FAISS index folder: {e}")