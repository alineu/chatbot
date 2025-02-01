import unittest
import json
import time
from unittest.mock import patch, Mock
with patch('auth.keycloak.initialize.validate_auth_token', return_value=lambda f: f):
    from api import app


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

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

    @patch("services.chatbot_service.detect_malicious_query", return_value=True)
    def test_pdf_chat_streaming_malicious_query(self, mock_detect_malicious):
        """Ensure API rejects prompt injection attempts."""
        response = self.client.get("/chat?query=malicious&user_id=123")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(json.loads(response.data), {
                         "error": "Your query contains unsafe instructions and cannot be processed."})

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

    @patch("services.qa_service.QAService.get_titan_streaming_response", side_effect=Exception("Simulated Failure"))
    def test_internal_server_error(self, mock_qa_service):
        """Ensure API handles internal errors gracefully."""
        response = self.client.get(
            "/chat?query=What is Form I-131?&user_id=123")
        self.assertEqual(response.status_code, 500)
        self.assertIn(b"Internal Server Error", response.data)


if __name__ == "__main__":
    unittest.main()
