# import pytest
# from unittest.mock import MagicMock, patch
# from utils.qa_service import QAService
# from botocore.exceptions import NoCredentialsError
# import json
# from langchain.prompts import PromptTemplate
# from config.constants import RAG_PROMPT


# @pytest.fixture
# def mock_qa_service():
#     """Fixture to create a QAService instance with mocked dependencies."""
#     with patch("utils.qa_service.boto3.client") as mock_boto_client, \
#          patch("utils.qa_service.BedrockEmbeddings") as mock_bedrock_embeddings, \
#          patch("utils.qa_service.FAISS.load_local") as mock_faiss_load:

#         # Mock Boto3 client
#         mock_boto_client.return_value = MagicMock()

#         # Mock Bedrock Embeddings
#         mock_bedrock_embeddings.return_value = MagicMock()

#         # Mock FAISS to prevent FileNotFoundError
#         mock_vector_store = MagicMock()
#         mock_faiss_load.return_value = mock_vector_store

#         service = QAService(
#             region_name="us-east-1",
#             index_folder_path="test_index_folder",
#             index_file_name="test_index"
#         )
#         return service


# def test_initialize_bedrock_client(mock_qa_service):
#     """Test AWS Bedrock client initialization."""
#     assert mock_qa_service.bedrock_client is not None

# # def test_initialize_bedrock_embeddings(mock_qa_service):
# #     """Test AWS Bedrock embeddings initialization."""
# #     assert mock_qa_service.bedrock_embeddings is not None

# # def test_load_vector_store_success(mock_qa_service):
# #     """Test successful loading of FAISS vector store."""
# #     assert mock_qa_service.vectorstore is not None
# #     mock_qa_service.vectorstore.similarity_search.assert_not_called()

# def test_load_vector_store_failure():
#     """Test loading FAISS vector store failure."""
#     with patch("utils.qa_service.FAISS.load_local", side_effect=FileNotFoundError("FAISS index not found at test_index_folder/test_index.faiss. Ensure admin indexed the documents.")):
#         with pytest.raises(FileNotFoundError, match="FAISS index not found at test_index_folder/test_index.faiss"):
#             QAService("us-east-1", "test_index_folder", "test_index")

# # def test_get_titan_streaming_response(mock_qa_service):
# #     """Test the Titan streaming response generation."""
# #     with patch("utils.qa_service.QAService._generate_prompt") as mock_generate_prompt, \
# #          patch("utils.qa_service.json.loads") as mock_json_loads:

# #         mock_generate_prompt.return_value = "Formatted prompt"
# #         mock_json_loads.side_effect = [{"chunk": {"bytes": json.dumps({"outputText": "Response chunk"}).encode()}}]

# #         result = mock_qa_service.get_titan_streaming_response("What is AI?")
# #         responses = list(result)

# #         assert len(responses) > 0
# #         assert "Response chunk" in responses[0]


# # def test_get_titan_streaming_response_failure(mock_qa_service):
# #     """Test error handling in Titan response."""
# #     with patch("utils.qa_service.QAService._generate_prompt") as mock_generate_prompt:
# #         mock_generate_prompt.return_value = "Formatted prompt"

# #         mock_qa_service.bedrock_client.invoke_model_with_response_stream.side_effect = Exception("Bedrock error")

# #         with pytest.raises(Exception, match="Bedrock error"):
# #             list(mock_qa_service.get_titan_streaming_response("What is AI?"))


# # def test_generate_prompt(mock_qa_service):
# #     """Test prompt generation with proper formatting."""
# #     context = "This is context"
# #     question = "What is AI?"
# #     prompt = PromptTemplate(template=RAG_PROMPT, input_variables=["context", "question"])
    
# #     formatted_prompt = prompt.format(context=context, question=question)
    
# #     expected_prompt = RAG_PROMPT.replace("{context}", context).replace("{question}", question)
    
# #     assert formatted_prompt == expected_prompt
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