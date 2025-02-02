# import pytest
# import json
# from unittest.mock import MagicMock, patch
# from services.qa_service import QAService
# from langchain.schema import Document


# @pytest.fixture
# def mock_bedrock_client():
#     client = MagicMock()
#     client.invoke_model_with_response_stream.return_value = {"body": [{"chunk": {"bytes": json.dumps(
#         {"outputText": "mocked response part 1"})}}, {"chunk": {"bytes": json.dumps({"outputText": "mocked response part 2"})}}]}
#     return client


# @pytest.fixture
# def mock_faiss_index():
#     mock_vectorstore = MagicMock()
#     mock_vectorstore.similarity_search.return_value = [Document(
#         page_content="mocked document content"), Document(page_content="another mocked document content")]
#     return mock_vectorstore


# @pytest.fixture
# def mock_documents():
#     return [Document(page_content="This is a test document."), Document(page_content="Another test document.")]


# @pytest.fixture
# def qa_service(mock_bedrock_client, mock_faiss_index, mock_documents):
#     with patch("services.qa_service.boto3.client", return_value=mock_bedrock_client), \
#             patch("services.qa_service.create_or_update_faiss_index", return_value=mock_faiss_index):
#         return QAService(
#             region_name="us-east-1",
#             index_folder_path="test_path",
#             index_file_name="test_index",
#             documents=mock_documents,
#             rag_prompt="Context: {context} \n Question: {question} \n History: {conversation_context}",
#             embedding_model_id="test_embedding_model",
#             llm_model_id="test_llm_model"
#         )


# def test_hybrid_search(qa_service):
#     query = "test query"
#     results = qa_service.hybrid_search(query)
#     assert isinstance(results, list)
#     assert len(results) > 0
#     assert "mocked document content" in results


# def test_get_titan_streaming_response(qa_service):
#     question = "What is AI?"
#     response_generator = qa_service.get_titan_streaming_response(question)
#     response = "".join(response_generator)
#     assert "mocked response" in response


# def test_initialize_bedrock_client(mock_documents):
#     with patch("services.qa_service.boto3.client") as mock_boto_client, \
#             patch("utils.faiss_manager.load_faiss_index", side_effect=FileNotFoundError), \
#             patch("utils.faiss_manager.FAISS.from_documents", return_value=MagicMock()):
#         service = QAService("us-east-1", "test_path", "test_index", mock_documents,
#                             "test_prompt", "test_embedding_model", "test_llm_model")
#         assert service.bedrock_client == mock_boto_client.return_value


# def test_initialize_bedrock_embeddings(mock_documents):
#     with patch("services.qa_service.BedrockEmbeddings") as mock_bedrock_embeddings, \
#             patch("utils.faiss_manager.load_faiss_index", side_effect=FileNotFoundError), \
#             patch("utils.faiss_manager.FAISS.from_documents", return_value=MagicMock()):
#         service = QAService("us-east-1", "test_path", "test_index", mock_documents,
#                             "test_prompt", "test_embedding_model", "test_llm_model")
#         assert service.bedrock_embeddings == mock_bedrock_embeddings.return_value


# tests/test_qa_service.py
import unittest
from unittest.mock import patch, MagicMock
from services.qa_service import QAService

class TestQAService(unittest.TestCase):

    @patch('services.qa_service.boto3.client')
    @patch('services.qa_service.BedrockEmbeddings')
    @patch('services.qa_service.create_or_update_faiss_index')
    def setUp(self, mock_faiss, mock_embeddings, mock_boto):
        # Mock AWS dependencies
        mock_boto.return_value = MagicMock()
        mock_embeddings.return_value = MagicMock()
        mock_faiss.return_value = MagicMock()
        
        # Initialize service with mock data
        self.service = QAService(
            region_name="us-west-2",
            index_folder_path="/fake",
            index_file_name="test.index",
            documents=[MagicMock(page_content="doc1"), MagicMock(page_content="doc2")],
            rag_prompt="fake-prompt",
            embedding_model_id="fake-embedding",
            llm_model_id="fake-llm"
        )

    def test_hybrid_search(self):
        """Test the hybrid search functionality"""
        # Mock FAISS results
        self.service.vectorstore.similarity_search.return_value = [
            MagicMock(page_content="result1"),
            MagicMock(page_content="result2")
        ]
        
        results = self.service.hybrid_search("test query", k=2)
        self.assertEqual(len(results), 4)  # 2 FAISS + 2 BM25 (mocked)
        self.service.vectorstore.similarity_search.assert_called_with("test query", k=2)

    @patch('services.qa_service.json.loads')
    def test_streaming_response(self, mock_json):
        """Test streaming response generation"""
        # Mock Bedrock response
        mock_response = {
            'body': [{'chunk': {'bytes': '{"outputText": "test response"}'}}]
        }
        self.service.bedrock_client.invoke_model_with_response_stream.return_value = mock_response
        mock_json.return_value = {"outputText": "test response"}
        
        # Test generator
        generator = self.service.get_titan_streaming_response("test question")
        self.assertEqual(list(generator), ["test response"])

if __name__ == '__main__':
    unittest.main()