import pytest
from unittest.mock import MagicMock, patch
from services.pdf_processor import PDFProcessor
from langchain.schema import Document


@pytest.fixture
def mock_embeddings():
    """Mock embeddings instance."""
    return MagicMock()


@pytest.fixture
def pdf_processor(mock_embeddings):
    """Create a PDFProcessor instance with mocked embeddings."""
    return PDFProcessor(mock_embeddings)

def test_split_text(pdf_processor):
    """Test splitting PDF text into chunks while preserving Document structure."""

    mock_pages = [
        Document(page_content="Q: What is citizenship?\nA: Citizenship is a legal status granting rights and responsibilities.")
    ]

    expected_chunks = [Document(metadata={'source': 'test.pdf'}, page_content='Q: What is citizenship? A: Citizenship is a legal status granting rights and responsibilities.')]

    with patch("services.pdf_processor.RecursiveCharacterTextSplitter.split_documents", return_value=expected_chunks) as mock_splitter:
        chunks = pdf_processor.split_text(mock_pages)
        assert all(isinstance(chunk, Document) for chunk in chunks)

        assert len(chunks) == len(expected_chunks)

        for expected, actual in zip(expected_chunks, chunks):
            assert expected.page_content == actual.page_content
            assert expected.metadata == actual.metadata

        mock_splitter.assert_called_once()
