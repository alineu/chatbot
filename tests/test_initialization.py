import os
import unittest
from unittest.mock import patch, MagicMock
from langchain.schema import Document

os.environ["TESTING"] = "true"

class TestServiceInitialization(unittest.TestCase):
    @patch('boto3.client')
    @patch('services.initialization.BedrockEmbeddings')
    @patch('services.initialization.S3Manager')
    @patch('services.initialization.PDFProcessor')
    @patch('services.initialization.clear_faiss_index_folder')
    @patch('services.initialization.os.remove')
    @patch('services.qa_service.create_or_update_faiss_index')
    def test_initialize_services(self, mock_faiss, mock_remove, mock_clear, mock_pdf_processor, 
                                mock_s3, mock_bedrock, mock_boto):
        # Mock AWS client
        mock_boto.return_value = MagicMock()
        mock_faiss.return_value = MagicMock()
        # Mock document processing pipeline
        mock_s3_instance = MagicMock()
        mock_s3.return_value = mock_s3_instance
        
        # Mock PDF processing
        mock_processor_instance = MagicMock()
        mock_processor_instance.split_text.return_value = ["processed_page"]
        mock_pdf_processor.return_value = mock_processor_instance
        
        # Mock file system operations
        with patch('services.initialization.os.listdir') as mock_listdir, \
            patch('services.initialization.os.path.exists') as mock_exists, \
            patch('services.initialization.os.path.join') as mock_join:
                
            mock_listdir.return_value = ["file1.pdf"]
            mock_exists.return_value = True
            mock_join.side_effect = lambda *args: "/mock/path/" + args[-1]
            
            # Mock PyPDFLoader
            with patch('services.initialization.PyPDFLoader') as mock_pdf_loader:
                mock_loader_instance = MagicMock()
                mock_loader_instance.load_and_split.return_value = [
                    MagicMock(Document(metadata={'source': 'file1.pdf'}, page_content='page1')),
                    MagicMock(Document(metadata={'source': 'file1.pdf'}, page_content='page2')),
                ]
                mock_pdf_loader.return_value = mock_loader_instance
                
                from services.initialization import initialize_services
                initialize_services()
                
                # Verify Bedrock client initialization
                mock_boto.assert_called_with('bedrock-runtime', region_name='us-east-1')
                mock_faiss.assert_called_once()
                mock_remove.assert_called_once()
                mock_clear.assert_called_once()
                mock_bedrock.assert_called_once()
                self.assertTrue(mock_join.call_count==2)
                self.assertTrue(mock_processor_instance.split_text.called)
    
    @patch('services.initialization.BedrockEmbeddings')
    def test_initialize_services_failure(self, mock_bedrock):
        """Test initialization failure handling"""
        mock_bedrock.side_effect = Exception("Mocked error")
        
        with self.assertRaises(RuntimeError):
            from services.initialization import initialize_services
            initialize_services()
            
if __name__ == '__main__':
    unittest.main()
