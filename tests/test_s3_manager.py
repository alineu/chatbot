import unittest
from unittest.mock import patch, MagicMock
import os
from botocore.exceptions import NoCredentialsError, BotoCoreError

# Assuming the S3Manager class is in a module named s3_manager
from services.s3_manager import S3Manager


class TestS3Manager(unittest.TestCase):

    @patch('services.s3_manager.boto3.client')
    @patch('services.s3_manager.os.makedirs')
    @patch('services.s3_manager.logger')
    def test_download_files_success(self, mock_logger, mock_makedirs, mock_boto3_client):
        # Mock the S3 client and its methods
        mock_s3_client = MagicMock()
        mock_boto3_client.return_value = mock_s3_client

        # Mock the response from list_objects_v2
        mock_s3_client.list_objects_v2.return_value = {
            'Contents': [
                {'Key': 'file1.pdf'},
                {'Key': 'file2.pdf'}
            ]
        }

        # Create an instance of S3Manager
        s3_manager = S3Manager(bucket_name='test-bucket')

        # Call the method to test
        local_path = '/tmp/downloads'
        s3_manager.download_files(local_path)

        # Assertions
        mock_makedirs.assert_called_once_with(local_path, exist_ok=True)
        mock_s3_client.list_objects_v2.assert_called_once_with(
            Bucket='test-bucket')
        mock_s3_client.download_file.assert_any_call(
            'test-bucket', 'file1.pdf', os.path.join(local_path, 'file1.pdf'))
        mock_s3_client.download_file.assert_any_call(
            'test-bucket', 'file2.pdf', os.path.join(local_path, 'file2.pdf'))
        mock_logger.info.assert_any_call(
            "Starting download of PDF files from S3 bucket.")
        mock_logger.info.assert_any_call("Downloading: file1.pdf")
        mock_logger.info.assert_any_call(
            "File downloaded successfully: /tmp/downloads/file1.pdf")
        mock_logger.info.assert_any_call("Downloading: file2.pdf")
        mock_logger.info.assert_any_call(
            "File downloaded successfully: /tmp/downloads/file2.pdf")

    @patch('services.s3_manager.boto3.client')
    @patch('services.s3_manager.os.makedirs')
    @patch('services.s3_manager.logger')
    def test_download_files_no_files_found(self, mock_logger, mock_makedirs, mock_boto3_client):
        # Mock the S3 client and its methods
        mock_s3_client = MagicMock()
        mock_boto3_client.return_value = mock_s3_client

        # Mock the response from list_objects_v2 with no contents
        mock_s3_client.list_objects_v2.return_value = {}

        # Create an instance of S3Manager
        s3_manager = S3Manager(bucket_name='test-bucket')

        # Call the method to test
        local_path = '/tmp/downloads'
        s3_manager.download_files(local_path)

        # Assertions
        mock_makedirs.assert_called_once_with(local_path, exist_ok=True)
        mock_s3_client.list_objects_v2.assert_called_once_with(
            Bucket='test-bucket')
        mock_logger.info.assert_any_call(
            "Starting download of PDF files from S3 bucket.")
        mock_logger.info.assert_any_call("No files found in the bucket.")
        mock_s3_client.download_file.assert_not_called()

    @patch('services.s3_manager.boto3.client')
    @patch('services.s3_manager.os.makedirs')
    @patch('services.s3_manager.logger')
    def test_download_files_no_credentials_error(self, mock_logger, mock_makedirs, mock_boto3_client):
        # Mock the S3 client to raise NoCredentialsError
        mock_s3_client = MagicMock()
        mock_boto3_client.return_value = mock_s3_client
        mock_s3_client.list_objects_v2.side_effect = NoCredentialsError()

        # Create an instance of S3Manager
        s3_manager = S3Manager(bucket_name='test-bucket')

        # Call the method to test
        local_path = '/tmp/downloads'
        s3_manager.download_files(local_path)

        # Assertions
        mock_makedirs.assert_called_once_with(local_path, exist_ok=True)
        mock_s3_client.list_objects_v2.assert_called_once_with(
            Bucket='test-bucket')
        mock_logger.error.assert_called_once_with(
            "AWS credentials not found. Please check your environment configuration.")
        mock_s3_client.download_file.assert_not_called()

    @patch('services.s3_manager.boto3.client')
    @patch('services.s3_manager.os.makedirs')
    @patch('services.s3_manager.logger')
    def test_download_files_boto_core_error(self, mock_logger, mock_makedirs, mock_boto3_client):
        # Mock the S3 client to raise BotoCoreError
        mock_s3_client = MagicMock()
        mock_boto3_client.return_value = mock_s3_client
        mock_s3_client.list_objects_v2.side_effect = BotoCoreError()

        # Create an instance of S3Manager
        s3_manager = S3Manager(bucket_name='test-bucket')

        # Call the method to test
        local_path = '/tmp/downloads'
        s3_manager.download_files(local_path)

        # Assertions
        mock_makedirs.assert_called_once_with(local_path, exist_ok=True)
        mock_s3_client.list_objects_v2.assert_called_once_with(
            Bucket='test-bucket')
        mock_logger.error.assert_called_once_with(
            "Error while accessing S3: An unspecified error occurred")
        mock_s3_client.download_file.assert_not_called()

    @patch('services.s3_manager.boto3.client')
    @patch('services.s3_manager.os.makedirs')
    @patch('services.s3_manager.logger')
    def test_download_files_general_exception(self, mock_logger, mock_makedirs, mock_boto3_client):
        # Mock the S3 client to raise a general exception
        mock_s3_client = MagicMock()
        mock_boto3_client.return_value = mock_s3_client
        mock_s3_client.list_objects_v2.side_effect = Exception(
            "Unexpected error")

        # Create an instance of S3Manager
        s3_manager = S3Manager(bucket_name='test-bucket')

        # Call the method to test
        local_path = '/tmp/downloads'
        s3_manager.download_files(local_path)

        # Assertions
        mock_makedirs.assert_called_once_with(local_path, exist_ok=True)
        mock_s3_client.list_objects_v2.assert_called_once_with(
            Bucket='test-bucket')
        mock_logger.error.assert_called_once_with(
            "An error occurred while downloading files: Unexpected error")
        mock_s3_client.download_file.assert_not_called()


if __name__ == '__main__':
    unittest.main()
