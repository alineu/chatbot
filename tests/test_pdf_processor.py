# import pytest
# from unittest.mock import MagicMock, patch
# from utils.pdf_processor import PDFProcessor


# @pytest.fixture
# def mock_pdf_processor():
#     """Fixture to create a PDFProcessor instance with mocked dependencies."""
#     with patch("utils.pdf_processor.boto3.client") as mock_boto_client, \
#          patch("utils.pdf_processor.BedrockEmbeddings") as mock_bedrock_embeddings:

#         # Mock Boto3 client
#         mock_boto_client.return_value = MagicMock()
#         # Mock Bedrock Embeddings
#         mock_bedrock_embeddings.return_value = MagicMock()

#         processor = PDFProcessor(
#             region_name="us-east-1",
#             index_folder_path="test_index_folder",
#             index_file_name="test_index"
#         )
#         return processor


# def test_initialize_bedrock_client(mock_pdf_processor):
#     """Test AWS Bedrock client initialization."""
#     assert mock_pdf_processor.bedrock_client is not None
#     mock_pdf_processor.bedrock_client.invoke_model_with_response_stream.assert_not_called()


# def test_initialize_bedrock_embeddings(mock_pdf_processor):
#     """Test AWS Bedrock embeddings initialization."""
#     assert mock_pdf_processor.bedrock_embeddings is not None
#     mock_pdf_processor.bedrock_embeddings.embed_query.assert_not_called()


# def test_split_text(mock_pdf_processor):
#     """Test text splitting functionality."""
#     sample_pages = ["Page 1 content.", "Page 2 content."]
#     with patch("utils.pdf_processor.RecursiveCharacterTextSplitter.split_documents", return_value=["chunk1", "chunk2"]) as mock_splitter:
#         chunks = mock_pdf_processor.split_text(sample_pages)

#         assert len(chunks) == 2
#         assert chunks == ["chunk1", "chunk2"]
#         mock_splitter.assert_called_once()


# def test_split_text_exception(mock_pdf_processor):
#     """Test error handling in split_text method."""
#     with patch("utils.pdf_processor.RecursiveCharacterTextSplitter.split_documents", side_effect=Exception("Split error")):
#         with pytest.raises(Exception, match="Split error"):
#             mock_pdf_processor.split_text(["Sample content"])


# @patch("utils.pdf_processor.FAISS.load_local")
# def test_create_or_update_vector_store_existing(mock_faiss_load, mock_pdf_processor):
#     """Test creating/updating FAISS vector store when existing store is found."""
#     mock_faiss_load.return_value = MagicMock()

#     documents = [{"content": "Sample document"}]
#     result = mock_pdf_processor.create_or_update_vector_store(documents)

#     assert result is True
#     mock_faiss_load.assert_called_once_with(
#         index_name="test_index",
#         folder_path="test_index_folder",
#         embeddings=mock_pdf_processor.bedrock_embeddings
#     )


# @patch("utils.pdf_processor.FAISS.load_local", side_effect=Exception("Index not found"))
# @patch("utils.pdf_processor.FAISS.from_documents")
# def test_create_or_update_vector_store_new(mock_faiss_from_docs, mock_faiss_load, mock_pdf_processor):
#     """Test creating FAISS vector store when no existing store is found."""
#     mock_vector_store = MagicMock()
#     mock_faiss_from_docs.return_value = mock_vector_store

#     documents = [{"content": "Sample document"}]
#     result = mock_pdf_processor.create_or_update_vector_store(documents)

#     assert result is True
#     mock_faiss_from_docs.assert_called_once_with(documents, mock_pdf_processor.bedrock_embeddings)
#     mock_vector_store.save_local.assert_called_once()
#     mock_faiss_load.assert_called_once()


# def test_create_or_update_vector_store_fail(mock_pdf_processor):
#     """Test FAISS vector store creation failure."""
#     with patch("utils.pdf_processor.FAISS.from_documents", side_effect=Exception("FAISS creation failed")):
#         result = mock_pdf_processor.create_or_update_vector_store([{"content": "Sample"}])
#         assert result is False

import pytest
from unittest.mock import MagicMock, patch
from utils.pdf_processor import PDFProcessor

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

    with patch("utils.pdf_processor.RecursiveCharacterTextSplitter.split_documents", return_value=["chunk1", "chunk2"]) as mock_splitter:
        chunks = pdf_processor.split_text(mock_pages)
        assert len(chunks) == 2
        mock_splitter.assert_called_once()
