import pytest
import unittest
from unittest.mock import patch, MagicMock
import json
from utils.qa_service import QAService

# Mock classes for FAISS and BedrockEmbeddings
class MockFAISS:
    def similarity_search(self, query, k):
        return [MagicMock(page_content=f"FAISS Result {i+1}") for i in range(k)]

class MockBedrockEmbeddings:
    def __init__(self, region_name, model_id, client):
        pass

class TestQAService(unittest.TestCase):

    @patch('utils.qa_service.boto3.client')
    @patch('utils.qa_service.load_faiss_index')
    @patch('utils.qa_service.pickle.load')
    @patch('utils.qa_service.os.path.exists')
    def setUp(self, mock_exists, mock_pickle_load, mock_load_faiss_index, mock_boto3_client):
        # Mock os.path.exists to return True (files exist)
        mock_exists.return_value = True

        # Mock pickle.load to return dummy data
        mock_pickle_load.side_effect = [
            MagicMock(),  # BM25 index
            ["Raw Document 1", "Raw Document 2"]  # Raw documents
        ]

        # Mock load_faiss_index to return a mock FAISS vector store
        mock_load_faiss_index.return_value = MockFAISS()

        # Mock boto3.client to return a mock Bedrock client
        mock_boto3_client.return_value = MagicMock()

        # Initialize QAService with mocked dependencies
        self.qa_service = QAService(
            region_name="us-west-2",
            index_folder_path="/fake/path",
            index_file_name="index",
            rag_prompt="fake-prompt",
            embedding_model_id="fake-embedding-model",
            llm_model_id="fake-llm-model"
        )

    @patch('utils.qa_service.os.path.exists')
    @patch('utils.qa_service.pickle.load')
    def test_init_success(self, mock_pickle_load, mock_exists):
        # Mock os.path.exists to return True (files exist)
        mock_exists.return_value = True

        # Mock pickle.load to return dummy data
        mock_pickle_load.side_effect = [
            MagicMock(),  # BM25 index
            ["Raw Document 1", "Raw Document 2"]  # Raw documents
        ]

        # Initialize QAService
        qa_service = QAService(
            region_name="us-west-2",
            index_folder_path="/fake/path",
            index_file_name="index",
            rag_prompt="fake-prompt",
            embedding_model_id="fake-embedding-model",
            llm_model_id="fake-llm-model"
        )

        # Assertions
        self.assertIsNotNone(qa_service.vectorstore)
        self.assertIsNotNone(qa_service.bm25_index)
        self.assertEqual(qa_service.raw_documents, ["Raw Document 1", "Raw Document 2"])

    @patch('utils.qa_service.os.path.exists')
    def test_init_missing_files(self, mock_exists):
        # Mock os.path.exists to return False (files do not exist)
        mock_exists.return_value = False

        # Initialize QAService and expect RuntimeError
        with self.assertRaises(RuntimeError):
            QAService(
                region_name="us-west-2",
                index_folder_path="/fake/path",
                index_file_name="index",
                rag_prompt="fake-prompt",
                embedding_model_id="fake-embedding-model",
                llm_model_id="fake-llm-model"
            )

    def test_hybrid_search(self):
        # Call hybrid_search
        query = "test query"
        results = self.qa_service.hybrid_search(query, k=2)

        # Assertions
        self.assertEqual(len(results), 4)  # 2 FAISS results + 2 BM25 results
        self.assertIn("FAISS Result 1", results)
        self.assertIn("FAISS Result 2", results)
        self.assertIn("Raw Document 1", results)
        self.assertIn("Raw Document 2", results)

    @patch('utils.qa_service.PromptTemplate')
    @patch('utils.qa_service.json.dumps')
    @patch('utils.qa_service.json.loads')
    def test_get_titan_streaming_response(self, mock_json_loads, mock_json_dumps, mock_prompt_template):
        # Mock PromptTemplate
        mock_prompt_template.return_value.format.return_value = "fake-prompt"

        # Mock json.dumps to return a dummy payload
        mock_json_dumps.return_value = "fake-payload"

        # Mock json.loads to return a dummy chunk
        mock_json_loads.return_value = {"outputText": "This is a streaming response."}

        # Mock the Bedrock client's invoke_model_with_response_stream method
        mock_streaming_response = {
            'body': [
                {'chunk': {'bytes': '{"outputText": "This is a streaming response."}'}}
            ]
        }
        self.qa_service.bedrock_client.invoke_model_with_response_stream.return_value = mock_streaming_response

        # Call get_titan_streaming_response
        question = "test question"
        conversation_history = [{"role": "user", "content": "Hello"}]
        response_chunks = list(self.qa_service.get_titan_streaming_response(question, conversation_history))

        # Assertions
        self.assertEqual(response_chunks, ["This is a ", "streaming r", "esponse."])
        mock_prompt_template.return_value.format.assert_called_once_with(
            context="FAISS Result 1",
            question=question,
            conversation_context="user: Hello"
        )
        self.qa_service.bedrock_client.invoke_model_with_response_stream.assert_called_once_with(
            modelId="fake-llm-model",
            body="fake-payload"
        )

    @patch('utils.qa_service.PromptTemplate')
    @patch('utils.qa_service.json.dumps')
    def test_get_titan_streaming_response_error(self, mock_json_dumps, mock_prompt_template):
        # Mock PromptTemplate
        mock_prompt_template.return_value.format.return_value = "fake-prompt"

        # Mock json.dumps to return a dummy payload
        mock_json_dumps.return_value = "fake-payload"

        # Mock the Bedrock client's invoke_model_with_response_stream method to raise an exception
        self.qa_service.bedrock_client.invoke_model_with_response_stream.side_effect = Exception("Test error")

        # Call get_titan_streaming_response and expect RuntimeError
        question = "test question"
        with self.assertRaises(RuntimeError):
            list(self.qa_service.get_titan_streaming_response(question))

        # Assertions
        mock_prompt_template.return_value.format.assert_called_once_with(
            context="FAISS Result 1",
            question=question,
            conversation_context=""
        )

if __name__ == '__main__':
    unittest.main()