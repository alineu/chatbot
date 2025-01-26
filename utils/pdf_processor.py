"""
PDF Processor Module

This module handles the processing of PDF files, including:
- Text extraction and splitting into manageable chunks.
- Embedding generation using AWS Bedrock.
- Storing extracted embeddings in a FAISS vector store.

Classes:
    - PDFProcessor: Handles PDF processing operations.

Dependencies:
    - boto3: AWS SDK for Python.
    - langchain_community: Handles text processing and embeddings.
    - FAISS: Vector search engine for storing and retrieving document embeddings.
"""

import boto3
from langchain_community.embeddings import BedrockEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config.logging_config import logger 
from config.constants import CHUNK_OVERLAP_SIZE, CHUNK_SIZE, EMBEDDING_MODEL_ID

class PDFProcessor:
    """
    Handles the processing of PDF files, including text chunking and embedding generation.
    """

    def __init__(self, region_name, index_folder_path, index_file_name):
        """
        Initialize the PDFProcessor.

        Args:
            region_name (str): AWS region for Bedrock.
            index_folder_path (str): Path to store FAISS index files.
            index_file_name (str): Name of the FAISS index file.
        """
        self.region_name = region_name
        self.embedding_model_id = EMBEDDING_MODEL_ID
        self.index_folder_path = index_folder_path
        self.index_file_name = index_file_name
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()

    def _initialize_bedrock_client(self):
        """Initialize AWS Bedrock client for embedding generation."""
        try:
            logger.info("Initializing Bedrock client for PDFProcessor...")
            return boto3.client('bedrock-runtime', region_name=self.region_name)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise

    def _initialize_bedrock_embeddings(self):
        """Initialize Bedrock Embeddings model."""
        try:
            logger.info("Initializing Bedrock embeddings for PDFProcessor...")
            return BedrockEmbeddings(model_id=self.embedding_model_id, client=self.bedrock_client)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock embeddings: {str(e)}")
            raise

    def split_text(self, pages):
        """
        Splits PDF text into smaller chunks for efficient processing.

        Args:
            pages (list): List of extracted pages from the PDF.

        Returns:
            list: List of text chunks.
        """
        try:
            logger.info(f"Splitting text into chunks of size {CHUNK_SIZE} with overlap of {CHUNK_OVERLAP_SIZE}...")
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP_SIZE)
            docs = text_splitter.split_documents(pages)
            logger.info(f"Successfully split text into {len(docs)} chunks.")
            return docs
        except Exception as e:
            logger.error(f"Error splitting text: {str(e)}")
            raise

    def create_or_update_vector_store(self, documents):
        """
        Creates or updates a FAISS vector store with the processed document embeddings.

        Args:
            documents (list): List of processed text chunks.

        Returns:
            bool: True if successful, False otherwise.
        """
        try:
            try:
                logger.info("Loading existing FAISS vector store...")
                vectorstore = FAISS.load_local(
                    index_name=self.index_file_name, 
                    folder_path=self.index_folder_path, 
                    embeddings=self.bedrock_embeddings
                )
            except Exception:
                logger.warning("No existing vector store found. Creating a new one.")
                vectorstore = FAISS.from_documents(documents, self.bedrock_embeddings)

            logger.info("Adding documents to vector store...")
            vectorstore.add_documents(documents)

            logger.info("Saving vector store...")
            vectorstore.save_local(index_name=self.index_file_name, folder_path=self.index_folder_path)
            logger.info("Vector store saved successfully.")
            return True
        except Exception as e:
            logger.error(f"Error processing vector store: {str(e)}")
            return False
