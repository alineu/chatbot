"""
FAISS Manager Module

This module provides helper functions to manage FAISS (Facebook AI Similarity 
Search) indexes used for fast and efficient similarity searches in large 
document collections.

Key Features:
- Clearing the FAISS index folder before indexing.
- Loading existing FAISS indexes from storage.
- Creating or updating FAISS indexes with new document embeddings.

Functions:
    - clear_faiss_index_folder: Deletes and recreates the FAISS index directory.
    - load_faiss_index: Loads an existing FAISS index from disk.
    - create_or_update_faiss_index: Creates a new or updates an existing FAISS index with new data.

Example Usage:
    clear_faiss_index_folder("./faiss_index")
    index = load_faiss_index("./faiss_index", "document_index", embeddings)
    create_or_update_faiss_index(documents, embeddings, "./faiss_index", "document_index")

Dependencies:
    - FAISS: Used for storing and querying vector embeddings efficiently.
    - os & shutil: For file and directory management.
    - logging: Provides logging for tracking operations.

Exception Handling:
    - Handles cases where the FAISS index file is missing and logs appropriate messages.
"""

import shutil
import pickle
import os
from langchain_community.vectorstores import FAISS
from config.logging_config import logger
from rank_bm25 import BM25Okapi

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

def create_or_update_faiss_index(documents, embeddings, index_folder_path, index_file_name):
    """Creates or updates FAISS index with given documents."""
    try:
        logger.info("Loading existing FAISS vector store...")
        vectorstore = load_faiss_index(index_folder_path, index_file_name, embeddings)
    except Exception:
        logger.warning("No existing vector store found. Creating a new one.")
        vectorstore = FAISS.from_documents(documents, embeddings)
    vectorstore.add_documents(documents)
    vectorstore.save_local(index_name=index_file_name, folder_path=index_folder_path)
    
    # Prepare raw text for BM25
    raw_texts = [doc.page_content for doc in documents]
    tokenized_corpus = [text.lower().split() for text in raw_texts]  # Tokenize for BM25

    # Save FAISS raw text for debugging
    text_data_path = os.path.join(index_folder_path, f"{index_file_name}_raw.pkl")
    with open(text_data_path, "wb") as f:
        pickle.dump(raw_texts, f)

    # Save BM25 Index
    bm25_index = BM25Okapi(tokenized_corpus)
    bm25_path = os.path.join(index_folder_path, f"{index_file_name}_bm25.pkl")
    with open(bm25_path, "wb") as f:
        pickle.dump(bm25_index, f)

    logger.info("FAISS vector store and BM25 index saved successfully.")

