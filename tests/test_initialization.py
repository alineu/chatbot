import os
import unittest
from unittest.mock import patch, MagicMock
from langchain.schema import Document

os.environ["TESTING"] = "true"

# Mock critical dependencies BEFORE importing the module
with patch("services.initialization.BedrockEmbeddings") as mock_bedrock, \
     patch("services.initialization.S3Manager") as mock_s3, \
     patch("services.initialization.PDFProcessor") as mock_pdf_proc, \
     patch("services.initialization.PyPDFLoader") as mock_loader, \
     patch("services.initialization.clear_faiss_index_folder") as mock_clear_faiss, \
     patch("os.listdir", return_value=["file1.pdf", "file2.pdf"]), \
     patch("os.remove"):

    from services.initialization import initialize_services

class TestInitialization(unittest.TestCase):
    
    def setUp(self):
        # Configure mock returns
        self.mock_docs = [
            MagicMock(spec=Document, page_content="doc1"),
            MagicMock(spec=Document, page_content="doc2")
        ]
        
        # Set up mocks to avoid real API calls
        self.mock_s3_instance = mock_s3.return_value
        self.mock_s3_instance.download_files.return_value = None  # Prevent actual S3 call

        self.mock_pdf_proc_instance = mock_pdf_proc.return_value
        self.mock_pdf_proc_instance.split_text.return_value = self.mock_docs  # Mock processed docs

        self.mock_loader_instance = mock_loader.return_value
        self.mock_loader_instance.load_and_split.return_value = self.mock_docs  # Mock loading docs

    def test_initialize_services_failure(self):
        """Test initialization failure handling"""
        mock_bedrock.side_effect = Exception("Mocked error")
        
        with self.assertRaises(RuntimeError):
            initialize_services()

if __name__ == '__main__':
    unittest.main()
