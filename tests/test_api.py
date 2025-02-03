# test_api.py (updated)
import unittest
from unittest.mock import patch, MagicMock, call
from flask import Flask, json, request
import os
from config.logging_config import logger
from langchain.schema import Document

# Mock environment variables before importing any application code
with patch('auth.keycloak.initialize.validate_auth_token', return_value=lambda f: f):
    with patch.dict(os.environ, {
        "PDF_S3_BUCKET": "test-bucket",
        "AWS_REGION": "us-east-1",
        "TESTING": "true",  # This is crucial to skip real initialization
        "INDEX_FOLDER_PATH": "mock_model",
        "PDF_LOCAL_FOLDER_PATH": "mock_data"
    }):
        from api import app
        from services.chatbot_service import process_chat_request

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.testing = True
        self.client = self.app.test_client()

    @patch('api.validate_auth_token')
    @patch('services.chatbot_service.detect_malicious_query')
    @patch('services.chatbot_service.get_user_session')
    @patch('services.chatbot_service.save_user_session')  # Add this mock
    def test_chat_endpoint_success(self, mock_save,mock_get_session, mock_detect, mock_auth):
        # Configure mocks
        mock_auth.return_value = lambda f: f
        mock_detect.return_value = False
        mock_session = MagicMock()
        mock_session.conversation_history = []
        mock_session.model_dump.return_value = {'conversation_history':[]}
        mock_get_session.return_value = mock_session

        # Mock QA service response
        with patch('api.qa_service') as mock_qa:
            mock_qa.get_titan_streaming_response.return_value = ["Test response"]
            
            response = self.client.get("/chat?query=test&user_id=123")
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Test response', b''.join(response.response))
            mock_save.assert_called_once_with(mock_session)