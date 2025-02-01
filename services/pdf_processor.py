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
            separators=["\n\n", "\nQ:", "\nA:"]  # Ensure Q & A stay together
        )
        return text_splitter.split_documents(pages)
