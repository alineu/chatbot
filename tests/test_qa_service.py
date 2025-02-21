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
            documents=[MagicMock(page_content="doc1"),
                       MagicMock(page_content="doc2")],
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
        self.service.vectorstore.similarity_search.assert_called_with(
            "test query", k=2)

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
        self.assertEqual(list(generator), ["test response "])


if __name__ == '__main__':
    unittest.main()
