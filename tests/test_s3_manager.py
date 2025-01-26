import unittest
import pytest
from unittest.mock import patch, Mock
from utils.s3_manager import S3Manager
from botocore.exceptions import NoCredentialsError
import os

class TestS3Manager(unittest.TestCase):
    @patch('utils.s3_manager.os.getenv')
    def test_init_missing_env_vars(self, mock_getenv):
        # Setup: simulate missing environment variables
        mock_getenv.return_value = None
        # Assert: check if ValueError is raised due to missing environment variables
        with self.assertRaises(ValueError):
            S3Manager()

    @patch('utils.s3_manager.boto3')
    @patch.dict(os.environ, {"PDF_LOCAL_FOLDER_PATH": "foo", "PDF_S3_BUCKET": "bar"})
    def test_init_success(self, mock_boto3_client):
        # Setup
        mock_s3_client = Mock()
        mock_boto3_client.client.return_value = mock_s3_client
        
        # Test the successful initialization
        manager = S3Manager()
        self.assertIsNotNone(manager.s3)

    @patch('utils.s3_manager.os')
    @patch('utils.s3_manager.boto3.client')
    def test_download_s3_pdf_files_no_files(self, mock_boto3_client, mock_os):
        # Setup
        mock_s3_client = Mock()
        mock_s3_client.list_objects_v2.return_value = {'Contents': []}
        mock_boto3_client.return_value = mock_s3_client
        manager = S3Manager()

        # Execute
        manager.download_s3_pdf_files()

        # Assert
        mock_os.makedirs.assert_called_once()
        mock_s3_client.download_file.assert_not_called()

    @patch('utils.s3_manager.os')
    @patch('utils.s3_manager.boto3.client')
    def test_download_s3_pdf_files_with_files(self, mock_boto3_client, mock_os):
        # Setup
        mock_s3_client = Mock()
        mock_s3_client.list_objects_v2.return_value = {
            'Contents': [{'Key': 'file1.pdf'}, {'Key': 'file2.pdf'}]
        }
        mock_boto3_client.return_value = mock_s3_client
        manager = S3Manager()
        mock_os.path.join.side_effect = lambda a, b: f"{a}/{b}"

        # Execute
        manager.download_s3_pdf_files()

        # Assert
        self.assertEqual(mock_s3_client.download_file.call_count, 2)
        mock_os.makedirs.assert_called_once()

    @patch('utils.s3_manager.os.makedirs')
    @patch('utils.s3_manager.boto3.client')
    def test_download_s3_pdf_files_credentials_error(self, mock_boto3_client, mock_makedirs):
        # Setup: Create a mock client and configure it to raise NoCredentialsError
        mock_s3_client = Mock()
        mock_s3_client.list_objects_v2.side_effect = NoCredentialsError()
        mock_boto3_client.return_value = mock_s3_client
        mock_makedirs = Mock()
        
        # Execute
        manager = S3Manager()
        
        # Assert that the error log is called with the expected message
        # Set up the logger to be checked if it gets called with the expected error message
        with patch('utils.s3_manager.logger.error') as mock_logger_error:
            manager.download_s3_pdf_files()
            mock_makedirs.assert_called_once()
            mock_logger_error.assert_called_with("AWS credentials not found. Please check your environment configuration.")

if __name__ == '__main__':
    unittest.main()
