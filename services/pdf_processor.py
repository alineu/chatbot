from langchain.text_splitter import RecursiveCharacterTextSplitter
from config.constants import CHUNK_SIZE, CHUNK_OVERLAP_SIZE
from langchain.schema import Document
from config.logging_config import logger


class PDFProcessor:
    """Handles text extraction and chunking from PDF files."""

    def __init__(self, embeddings_model):
        self.embeddings_model = embeddings_model

    def split_text(self, pages):
        """Splits PDF text into chunks for vectorization while ensuring Q&A pairs stay together."""

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP_SIZE,
            separators=["\n\n", "\nQ:", "\nA:"],
            keep_separator=True
        )

        split_docs = text_splitter.split_documents(pages)

        cleaned_chunks = []
        buffer = None

        for doc in split_docs:
            chunk_text = doc.page_content.strip()

            if chunk_text.startswith("Q:"):
                if buffer:
                    cleaned_chunks.append(
                        Document(page_content=buffer.strip(), metadata=doc.metadata))
                buffer = chunk_text
            elif buffer:
                buffer += " " + chunk_text
            else:
                cleaned_chunks.append(doc)

        if buffer:
            cleaned_chunks.append(
                Document(page_content=buffer.strip(), metadata=split_docs[-1].metadata))
        return cleaned_chunks
