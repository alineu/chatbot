import os
import unittest
from unittest.mock import patch
from services.initialization import initialize_services  # Update import path
from langchain.schema import Document


class TestInitialization(unittest.TestCase):

    def setUp(self):
        # Mock environment variables
        self.env_patcher = patch.dict(os.environ, {
            "PDF_S3_BUCKET": "test-bucket"
        })
        self.env_patcher.start()

        # Mock external dependencies
        self.mock_bedrock = patch(
            "services.initialization.BedrockEmbeddings").start()
        self.mock_s3_manager = patch(
            "services.initialization.S3Manager").start()
        self.mock_pdf_processor = patch(
            "services.initialization.PDFProcessor").start()
        self.mock_qa_service = patch(
            "services.initialization.QAService").start()
        self.mock_clear_faiss = patch(
            "services.initialization.clear_faiss_index_folder").start()

        # Simulate PDF file download and processing
        self.mock_s3_manager.return_value.download_files.return_value = None
        self.mock_pdf_processor.return_value.split_text.return_value = [
            "mock_page_1", "mock_page_2"]

        # Mock PyPDFLoader and os.listdir to simulate PDF files
        self.mock_pypdf_loader = patch(
            "services.initialization.PyPDFLoader").start()
        self.mock_pypdf_loader.return_value.load_and_split.return_value = [
            Document(page_content="Mocked page content 1",
                     metadata={"source": "mock_pdf_1"}),
            Document(page_content="Mocked page content 2",
                     metadata={"source": "mock_pdf_2"}),
        ]
        self.os_listdir_patcher = patch("os.listdir", return_value=[
                                        "file1.pdf", "file2.pdf"])
        self.os_remove_patcher = patch("os.remove")
        self.mock_os_remove = self.os_remove_patcher.start()
        self.os_listdir_patcher.start()

    def tearDown(self):
        # Stop all patchers
        self.env_patcher.stop()
        patch.stopall()
        self.os_listdir_patcher.stop()
        self.os_remove_patcher.stop()

    def test_initialize_services_success(self):
        """Ensure successful initialization of services."""
        # Act
        qa_service = initialize_services()

        # Assert
        self.assertIsNotNone(qa_service)
        self.mock_clear_faiss.assert_called_once()
        self.mock_s3_manager.return_value.download_files.assert_called_once()
        self.mock_pdf_processor.return_value.split_text.assert_called()
        self.mock_s3_manager.assert_called_once()

    @patch("services.initialization.logger.error")
    def test_initialize_services_failure(self, mock_logger):
        """Ensure initialization failure is handled properly."""
        # Arrange
        self.mock_bedrock.side_effect = Exception("Embedding Failure")

        # Act/Assert
        with self.assertRaises(RuntimeError):
            initialize_services()
        mock_logger.assert_called_with(
            "Service initialization failed: Embedding Failure")


if __name__ == '__main__':
    unittest.main()
