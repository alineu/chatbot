import json
import unittest
from unittest.mock import Mock, patch
from api import app
import os
import time

class TestAPI(unittest.TestCase):

    def setUp(self):
        # Set up the Flask test client
        self.app = app
        self.app.testing = True
        self.client = self.app.test_client()

        # Mock environment variables
        self.env_patcher = patch.dict(os.environ, {
            "INDEX_FOLDER_PATH": "model",
            "AWS_REGION": "us-east-1",
            "INDEX_FILE_NAME": "pdf_qa.index",
            "PDF_LOCAL_FOLDER_PATH": "data",
            "PDF_S3_BUCKET": "test-bucket"
        })
        self.env_patcher.start()

    def tearDown(self):
        # Stop the patchers
        self.env_patcher.stop()


    # -------------------- Basic Request Validation --------------------

    def test_missing_query_param(self):
        """Ensure API rejects requests with missing 'query' parameter."""
        response = self.client.get("/chat?query=hello")
        self.assertEqual(response.status_code, 400)
        if response.is_json:
            assert response.json == {"error": "Missing required parameters (query, user_id)"}
        else:
            assert b"400 Bad Request" in response.data
    # -------------------- Prompt Injection Defense --------------------

    @patch('api.detect_malicious_query')
    def test_pdf_chat_streaming_malicious_query(self, mock_detect_malicious_query):
        # Mock the malicious query detection
        mock_detect_malicious_query.return_value = True
 
        # Test the /chat endpoint with a malicious query
        response = self.client.get("/chat?query=malicious&user_id=123")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.data), {"error": "Your query contains unsafe instructions and cannot be processed."})


    def test_missing_user_id_param(self):
        """Ensure API rejects requests with missing 'user_id' parameter."""
        response = self.client.get("/chat?user_id=123")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.data), {"error": "Missing required parameters (query, user_id)"})



# -------------------- Handling of Out-of-Scope Queries --------------------

    @patch("utils.qa_service.QAService.get_titan_streaming_response", return_value=iter(["I'm sorry, I can't answer that."]))
    def test_out_of_scope_query(self,mock_qa_service):
        """Ensure chatbot correctly handles out-of-scope queries."""
        with patch("api.get_user_session") as mock_get_session, \
            patch("api.save_user_session") as mock_save_session:
            
            mock_get_session.return_value = Mock(user_id="123", conversation_history=[])
            mock_save_session.return_value = None

            response = self.client.get("/chat?query=Tell me about astrophysics&user_id=123")

            assert response.status_code == 200
            assert b"I'm sorry, I can't answer that." in response.data
            mock_qa_service.assert_called_once()
            mock_get_session.assert_called_once()
            mock_save_session.assert_called_once()

# # -------------------- Rate Limiting Enforcement --------------------
    @patch("utils.qa_service.QAService.get_titan_streaming_response", return_value=iter(["Hi", "Hi", "Hi", "Hi", "Hi"]))
    def test_rate_limit(self, mock_qa_service):
        """Ensure rate limiting is enforced properly."""
        time.sleep(1)
        with patch("api.get_user_session") as mock_get_session, \
            patch("api.save_user_session") as mock_save_session:
            for _ in range(4):  # 4 request allowed per second
                response = self.client.get("/chat?query=Hi&user_id=123")
                assert response.status_code == 200

            response = self.client.get("/chat?query=Hi&user_id=123")
            assert response.status_code == 429  # Too many requests
            self.assertEqual(mock_qa_service.call_count, 4)
            self.assertEqual(mock_get_session.call_count, 4)


# # -------------------- Internal Error Handling --------------------

    @patch("utils.qa_service.QAService.get_titan_streaming_response", side_effect=Exception("Simulated Failure"))
    def test_internal_server_error(self, mock_qa_service):
        """Ensure API handles internal errors gracefully."""
        with patch("api.get_user_session") as mock_get_session, \
            patch("api.save_user_session") as mock_save_session:
            response = self.client.get("/chat?query=What is Form I-131?&user_id=123")
            assert response.status_code == 500
            assert b"Internal server error occurred" in response.data
            mock_qa_service.assert_called_once()
            mock_get_session.assert_called_once()
            mock_save_session.assert_not_called()

# import unittest
# from unittest.mock import patch, MagicMock
# from flask import Flask, request
# from flask.testing import FlaskClient
# import os
# import json

# # Import the app from api.py
# from api import app

# class TestAPI(unittest.TestCase):

#     def setUp(self):
#         # Set up the Flask test client
#         self.app = app
#         self.app.testing = True
#         self.client = self.app.test_client()

#         # Mock environment variables
#         self.env_patcher = patch.dict(os.environ, {
#             "INDEX_FOLDER_PATH": "model",
#             "AWS_REGION": "us-east-1",
#             "INDEX_FILE_NAME": "pdf_qa.index",
#             "PDF_LOCAL_FOLDER_PATH": "data",
#             "PDF_S3_BUCKET": "test-bucket"
#         })
#         self.env_patcher.start()

#     def tearDown(self):
#         # Stop the patchers
#         self.env_patcher.stop()

#     @patch('api.BedrockEmbeddings')
#     @patch('api.S3Manager')
#     @patch('api.PDFProcessor')
#     @patch('api.clear_faiss_index_folder')
#     @patch('api.QAService')
#     def test_initialization(self, mock_qa_service, mock_clear_faiss, mock_pdf_processor, mock_s3_manager, mock_bedrock_embeddings):
#         # Test that the application initializes correctly
#         from api import bedrock_embeddings, s3_manager, pdf_processor, qa_service

#         # Assert that the AWS Bedrock embeddings were initialized
#         mock_bedrock_embeddings.assert_called_once_with(region_name="us-east-1", model_id="EMBEDDING_MODEL_ID")

#         # Assert that the S3 manager was initialized
#         mock_s3_manager.assert_called_once_with("test-bucket")

#         # Assert that the PDF processor was initialized
#         mock_pdf_processor.assert_called_once_with(bedrock_embeddings)

#         # Assert that the FAISS index folder was cleared
#         mock_clear_faiss.assert_called_once_with("model")

#         # Assert that the QA service was initialized
#         mock_qa_service.assert_called_once()

#     @patch('api.get_user_session')
#     @patch('api.save_user_session')
#     @patch('api.detect_malicious_query')
#     @patch('api.QAService')
#     def test_pdf_chat_streaming(self, mock_qa_service, mock_detect_malicious_query, mock_save_user_session, mock_get_user_session):
#         # Mock the QA service's streaming response
#         mock_qa_instance = mock_qa_service.return_value
#         mock_qa_instance.get_titan_streaming_response.return_value = ["chunk1", "chunk2", "chunk3"]

#         # Mock the user session
#         mock_user_session = MagicMock()
#         mock_user_session.conversation_history = []
#         mock_get_user_session.return_value = mock_user_session

#         # Mock the malicious query detection
#         mock_detect_malicious_query.return_value = False

#         # Test the /chat endpoint
#         response = self.client.get("/chat?query=test&user_id=123")
#         self.assertEqual(response.status_code, 200)

#         # Assert that the response is streamed correctly
#         self.assertEqual(b"".join(response.response), b"chunk1chunk2chunk3")

#         # Assert that the conversation history was updated
#         mock_save_user_session.assert_called_once_with(mock_user_session)
#         self.assertEqual(mock_user_session.conversation_history, [
#             {"role": "user", "content": "test"},
#             {"role": "assistant", "content": "chunk1chunk2chunk3"}
#         ])

#     @patch('api.detect_malicious_query')
#     def test_pdf_chat_streaming_malicious_query(self, mock_detect_malicious_query):
#         # Mock the malicious query detection
#         mock_detect_malicious_query.return_value = True

#         # Test the /chat endpoint with a malicious query
#         response = self.client.get("/chat?query=malicious&user_id=123")
#         self.assertEqual(response.status_code, 400)
#         self.assertEqual(json.loads(response.data), {"error": "Your query contains unsafe instructions and cannot be processed."})

#     def test_pdf_chat_streaming_missing_parameters(self):
#         # Test the /chat endpoint with missing parameters
#         response = self.client.get("/chat")
#         self.assertEqual(response.status_code, 400)
#         self.assertEqual(json.loads(response.data), {"error": "Missing required parameters (query, user_id)"})

# if __name__ == "__main__":
#     unittest.main()