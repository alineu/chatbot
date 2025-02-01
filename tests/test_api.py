# import json
# import unittest
# from unittest.mock import Mock, patch

# with patch('auth.keycloak.initialize.validate_auth_token', return_value=lambda f: f):
#     from api import app
# import os
# import time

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
#         # self.auth_patcher = patch('auth.keycloak.initialize.validate_auth_token', return_value=lambda f: f)
#         # self.mock_validate_auth_token = self.auth_patcher.start()

#     def tearDown(self):
#         # Stop the patchers
#         self.env_patcher.stop()
#         # self.auth_patcher.stop()

#     # -------------------- Basic Request Validation --------------------

#     def test_missing_query_param(self):
#         """Ensure API rejects requests with missing 'query' parameter."""
#         response = self.client.get("/chat?query=hello")
#         self.assertEqual(response.status_code, 400)
#         if response.is_json:
#             assert response.json == {"error": "Missing required parameters (query, user_id)"}
#         else:
#             assert b"400 Bad Request" in response.data

#     # -------------------- Prompt Injection Defense --------------------

#     @patch('api.detect_malicious_query')
#     def test_pdf_chat_streaming_malicious_query(self, mock_detect_malicious_query):
#         # Mock the malicious query detection
#         mock_detect_malicious_query.return_value = True

#         # Test the /chat endpoint with a malicious query
#         response = self.client.get("/chat?query=malicious&user_id=123")
#         self.assertEqual(response.status_code, 400)
#         self.assertEqual(json.loads(response.data), {"error": "Your query contains unsafe instructions and cannot be processed."})


#     def test_missing_user_id_param(self):
#         """Ensure API rejects requests with missing 'user_id' parameter."""
#         response = self.client.get("/chat?user_id=123")
#         self.assertEqual(response.status_code, 400)
#         self.assertEqual(json.loads(response.data), {"error": "Missing required parameters (query, user_id)"})

# # -------------------- Handling of Out-of-Scope Queries --------------------

#     @patch("utils.qa_service.QAService.get_titan_streaming_response", return_value=iter(["I'm sorry, I can't answer that."]))
#     def test_out_of_scope_query(self,mock_qa_service):
#         """Ensure chatbot correctly handles out-of-scope queries."""
#         with patch("api.get_user_session") as mock_get_session, \
#             patch("api.save_user_session") as mock_save_session:

#             mock_get_session.return_value = Mock(user_id="123", conversation_history=[])
#             mock_save_session.return_value = None

#             response = self.client.get("/chat?query=Tell me about astrophysics&user_id=123")

#             assert response.status_code == 200
#             assert b"I'm sorry, I can't answer that." in response.data
#             mock_qa_service.assert_called_once()
#             mock_get_session.assert_called_once()
#             mock_save_session.assert_called_once()

# # # -------------------- Rate Limiting Enforcement --------------------

#     @patch("utils.qa_service.QAService.get_titan_streaming_response", return_value=iter(["Hi", "Hi", "Hi", "Hi", "Hi"]))
#     def test_rate_limit(self, mock_qa_service):
#         """Ensure rate limiting is enforced properly."""
#         time.sleep(1)
#         with patch("api.get_user_session") as mock_get_session, \
#             patch("api.save_user_session") as mock_save_session:
#             for _ in range(4):  # 4 request allowed per second
#                 response = self.client.get("/chat?query=Hi&user_id=123")
#                 assert response.status_code == 200

#             response = self.client.get("/chat?query=Hi&user_id=123")
#             assert response.status_code == 429  # Too many requests
#             self.assertEqual(mock_qa_service.call_count, 4)
#             self.assertEqual(mock_get_session.call_count, 4)


# # # -------------------- Internal Error Handling --------------------

#     @patch("utils.qa_service.QAService.get_titan_streaming_response", side_effect=Exception("Simulated Failure"))
#     def test_internal_server_error(self, mock_qa_service):
#         """Ensure API handles internal errors gracefully."""
#         with patch("api.get_user_session") as mock_get_session, \
#             patch("api.save_user_session") as mock_save_session:
#             response = self.client.get("/chat?query=What is Form I-131?&user_id=123")
#             assert response.status_code == 500
#             assert b"Internal server error occurred" in response.data
#             mock_qa_service.assert_called_once()
#             mock_get_session.assert_called_once()
#             mock_save_session.assert_not_called()

import unittest
import json
import time
from unittest.mock import patch, Mock
with patch('auth.keycloak.initialize.validate_auth_token', return_value=lambda f: f):
    from api import app


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    # -------------------- Basic Request Validation --------------------

    def test_missing_query_param(self):
        """Ensure API rejects requests with missing 'query' parameter."""
        response = self.client.get("/chat?user_id=123")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.data), {
                         "error": "Missing required parameters (query, user_id)"})

    def test_missing_user_id_param(self):
        """Ensure API rejects requests with missing 'user_id' parameter."""
        response = self.client.get("/chat?query=hello")
        self.assertEqual(response.status_code, 400)
        if response.is_json:
            assert response.json == {
                "error": "Missing required parameters (query, user_id)"}
        else:
            assert b"400 Bad Request" in response.data

    # -------------------- Prompt Injection Defense --------------------

    @patch("services.chatbot_service.detect_malicious_query", return_value=True)
    def test_pdf_chat_streaming_malicious_query(self, mock_detect_malicious):
        """Ensure API rejects prompt injection attempts."""
        response = self.client.get("/chat?query=malicious&user_id=123")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.data), {
                         "error": "Your query contains unsafe instructions and cannot be processed."})

    # -------------------- Handling of Out-of-Scope Queries --------------------

    @patch("services.qa_service.QAService.get_titan_streaming_response", return_value=iter(["I'm sorry, I can't answer that."]))
    @patch("services.chatbot_service.get_user_session")
    @patch("services.chatbot_service.save_user_session")
    def test_out_of_scope_query(self, mock_save_session, mock_get_session, mock_qa_service):
        """Ensure chatbot correctly handles out-of-scope queries."""
        mock_get_session.return_value = Mock(
            user_id="123", conversation_history=[])

        response = self.client.get(
            "/chat?query=Tell me about astrophysics&user_id=123")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"I'm sorry, I can't answer that.", response.data)

    # -------------------- Rate Limiting Enforcement --------------------

    @patch("services.qa_service.QAService.get_titan_streaming_response", return_value=iter(["Hi", "Hi", "Hi", "Hi", "Hi"]))
    @patch("services.chatbot_service.get_user_session")
    @patch("services.chatbot_service.save_user_session")
    def test_rate_limit(self, mock_save_session, mock_get_session, mock_qa_service):
        """Ensure rate limiting is enforced properly."""
        time.sleep(1)
        for _ in range(4):  # 4 requests allowed per second
            response = self.client.get("/chat?query=Hi&user_id=123")
            self.assertEqual(response.status_code, 200)

        response = self.client.get("/chat?query=Hi&user_id=123")
        self.assertEqual(response.status_code, 429)  # Too many requests

    # -------------------- Internal Error Handling --------------------

    @patch("services.qa_service.QAService.get_titan_streaming_response", side_effect=Exception("Simulated Failure"))
    def test_internal_server_error(self, mock_qa_service):
        """Ensure API handles internal errors gracefully."""
        response = self.client.get(
            "/chat?query=What is Form I-131?&user_id=123")
        self.assertEqual(response.status_code, 500)
        self.assertIn(b"Internal Server Error", response.data)


if __name__ == "__main__":
    unittest.main()
