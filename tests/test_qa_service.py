import pytest
from unittest.mock import patch, MagicMock
import json
from utils.qa_service import QAService

@pytest.fixture
def mock_qa_service():
    """Fixture to create a QAService instance with mocked dependencies."""
    with patch("utils.qa_service.boto3.client") as mock_boto_client, \
         patch("utils.qa_service.BedrockEmbeddings") as mock_bedrock_embeddings, \
         patch("utils.qa_service.load_faiss_index") as mock_load_faiss:

        mock_boto_client.return_value = MagicMock()
        mock_load_faiss.return_value = MagicMock()
        
        qa_service = QAService(
            region_name="us-east-1",
            index_folder_path="test_index_folder",
            index_file_name="test_index",
            rag_prompt="Context: {context}, Question: {question}",
            embedding_model_id="test-embedding",
            llm_model_id="test-llm"
        )
        
        return qa_service


def test_get_titan_streaming_response(mock_qa_service):
    """Test the Titan streaming response generation."""

    # Mock FAISS similarity search to return dummy document chunks
    mock_qa_service.vectorstore.similarity_search.return_value = [
        MagicMock(page_content="mocked page content 1"),
        MagicMock(page_content="mocked page content 2")
    ]

    # Mock Bedrock streaming response
    mock_stream_response = {'body':[
        {'chunk': {'bytes': json.dumps({'outputText': 'Hello'}).encode()}},
        {'chunk': {'bytes': json.dumps({'outputText': ' World'}).encode()}}
    ]}

    with patch("utils.qa_service.PromptTemplate.format", return_value="Formatted prompt") as mock_format, \
         patch.object(mock_qa_service.bedrock_client, "invoke_model_with_response_stream", return_value=mock_stream_response):

        response_stream = mock_qa_service.get_titan_streaming_response("What is AI?")
        responses = list(response_stream)

        assert len(responses) > 0
        assert "Hello World" in responses[-1]
        mock_format.assert_called_once()
        mock_qa_service.vectorstore.similarity_search.assert_called_once_with(query="What is AI?", k=2)


def test_initialize_bedrock_client(mock_qa_service):
    """Test AWS Bedrock client initialization."""
    assert mock_qa_service.bedrock_client is not None

def test_initialize_bedrock_embeddings(mock_qa_service):
    """Test AWS Bedrock embeddings initialization."""
    assert mock_qa_service.bedrock_embeddings is not None