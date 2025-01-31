"""
PDF Processor Module

This module provides functionality to process PDF files by splitting them into 
smaller text chunks for efficient storage and retrieval. It is an essential 
component of the document processing pipeline, converting PDF content into 
vector representations.

Key Features:
- Splitting PDF documents into smaller, manageable chunks.
- Preparing documents for embedding and vector storage.
- Efficient text processing with customizable chunk sizes and overlap.

Classes:
    - PDFProcessor: Handles splitting text and preparing it for embedding.

Example Usage:
    pdf_processor = PDFProcessor(embeddings_model)
    chunks = pdf_processor.split_text(pages)

Dependencies:
    - langchain.text_splitter: Used for chunking PDF text.
    - logging: Provides logging for processing steps.
    - boto3: AWS integration for embedding operations.

Constants Used:
    - CHUNK_SIZE: The maximum size of each text chunk.
    - CHUNK_OVERLAP_SIZE: The overlapping region for better context retention.
"""

from langchain.text_splitter import RecursiveCharacterTextSplitter
from config.constants import CHUNK_SIZE, CHUNK_OVERLAP_SIZE

class PDFProcessor:
    """Handles text extraction and chunking from PDF files."""

    def __init__(self, embeddings_model):
        self.embeddings_model = embeddings_model

    def split_text(self, pages):
        """Splits PDF text into chunks for vectorization."""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE, 
            chunk_overlap=CHUNK_OVERLAP_SIZE,
            separators=["\n\n", "\nQ:", "\nA:"]  # Ensure questions & answers stay together
            )
        return text_splitter.split_documents(pages)