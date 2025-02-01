import shutil
import os
from langchain_community.vectorstores import FAISS
from config.logging_config import logger

def clear_faiss_index_folder(folder_path: str):
    """Clears FAISS index folder and recreates it."""
    try:
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
            logger.info(f"Cleared FAISS index folder: {folder_path}")
        os.makedirs(folder_path, exist_ok=True)
        logger.info(f"FAISS index folder ready: {folder_path}")
    except Exception as e:
        logger.error(f"Error clearing FAISS index folder: {e}")
        raise

def load_faiss_index(index_folder_path, index_file_name, embeddings):
    """Loads FAISS index from storage."""
    index_path = os.path.join(index_folder_path, f"{index_file_name}.faiss")
    if not os.path.exists(index_path):
        raise FileNotFoundError(f"FAISS index not found at {index_path}")
    return FAISS.load_local(index_name=index_file_name, 
                            folder_path=index_folder_path, 
                            embeddings=embeddings, 
                            allow_dangerous_deserialization=True)

def create_or_update_faiss_index(documents, embeddings, index_folder_path, 
                                 index_file_name):
    """Creates or updates FAISS index with given documents."""
    try:
        logger.info("Loading existing FAISS vector store...")
        vectorstore = load_faiss_index(index_folder_path, index_file_name, 
                                       embeddings)
    except Exception:
        logger.warning("No existing vector store found. Creating a new one.")
        vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.add_documents(documents)
    vectorstore.save_local(index_name=index_file_name, 
                           folder_path=index_folder_path)
    
    return vectorstore