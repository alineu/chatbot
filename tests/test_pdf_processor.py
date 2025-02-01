import pytest
from unittest.mock import MagicMock, patch
from services.pdf_processor import PDFProcessor


@pytest.fixture
def mock_embeddings():
    """Mock embeddings instance."""
    return MagicMock()


@pytest.fixture
def pdf_processor(mock_embeddings):
    """Create a PDFProcessor instance with mocked embeddings."""
    return PDFProcessor(mock_embeddings)


def test_split_text(pdf_processor):
    """Test splitting PDF text into chunks."""
    mock_pages = [MagicMock(page_content="This is a test document.")]

    with patch("services.pdf_processor.RecursiveCharacterTextSplitter.split_documents", return_value=["chunk1", "chunk2"]) as mock_splitter:
        chunks = pdf_processor.split_text(mock_pages)
        assert len(chunks) == 2
        mock_splitter.assert_called_once()
