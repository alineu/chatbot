import unittest
from unittest.mock import patch, MagicMock
from flask import Flask
from services.chatbot_service import process_chat_request  # Replace with the actual import

class TestChatbotService(unittest.TestCase):

    def setUp(self):
        # Mock Flask request context
        self.app = Flask(__name__)
        self.app.testing = True
        self.client = self.app.test_client()

    @patch('services.chatbot_service.detect_malicious_query', return_value=False)
    @patch('services.chatbot_service.get_user_session')
    @patch('services.chatbot_service.save_user_session')
    def test_process_chat_request_success(self, mock_save_session, mock_get_session, mock_detect_malicious):
        """Test successful chat request processing."""
        mock_get_session.return_value = MagicMock(conversation_history=[])
        mock_qa_service = MagicMock()
        mock_qa_service.get_titan_streaming_response.return_value = iter(["chunk 1", "chunk 2"])

        with self.app.test_request_context("/chat?query=hello&user_id=123"):
            response = process_chat_request(mock_qa_service)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(list(response.response), ["chunk 1", "chunk 2"])

    @patch('services.chatbot_service.detect_malicious_query', return_value=True)
    def test_process_chat_request_malicious_query(self, mock_detect_malicious):
        """Test chat request with malicious query."""
        with self.app.test_request_context("/chat?query=malicious&user_id=123"):
            response, status_code = process_chat_request(MagicMock())
            self.assertEqual(status_code, 400)
            self.assertEqual(response.json, {"error": "Your query contains unsafe instructions and cannot be processed."})

    def test_process_chat_request_missing_params(self):
        """Test chat request with missing query or user_id."""
        with self.app.test_request_context("/chat?query=hello"):
            response, status_code = process_chat_request(MagicMock())
            self.assertEqual(status_code, 400)
            self.assertEqual(response.json, {"error": "Missing required parameters (query, user_id)"})

        with self.app.test_request_context("/chat?user_id=123"):
            response, status_code = process_chat_request(MagicMock())
            self.assertEqual(status_code, 400)
            self.assertEqual(response.json, {"error": "Missing required parameters (query, user_id)"})
            
if __name__ == '__main__':
    unittest.main()