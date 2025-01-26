import pytest
import os
import shutil
import pypdf
from unittest.mock import MagicMock
from utils.pdf_processor import PDFProcessor
from utils.s3_manager import S3Manager
from utils.faiss_manager import download_and_process_files, clear_faiss_index_folder


@pytest.fixture
def mock_s3_manager(tmp_path):
    """Mock S3Manager with a temporary directory and dummy PDFs."""
    s3_manager = MagicMock(spec=S3Manager)
    s3_manager.local_pdf_folder = str(tmp_path / "pdf_files")
    os.makedirs(s3_manager.local_pdf_folder, exist_ok=True)

    # Helper function to create a non-empty PDF file
    def create_dummy_pdf(file_path, text="Sample PDF content"):
        with open(file_path, "wb") as f:
            writer = pypdf.PdfWriter()
            writer.add_page(pypdf.PageObject.create_blank_page(width=300, height=200))
            writer.write(f)

    # Mock the method to create valid test PDF files
    s3_manager.download_s3_pdf_files.side_effect = lambda: [
        create_dummy_pdf(os.path.join(s3_manager.local_pdf_folder, "test1.pdf")),
        create_dummy_pdf(os.path.join(s3_manager.local_pdf_folder, "test2.pdf")),
    ]
    return s3_manager


@pytest.fixture
def mock_pdf_processor():
    """Mock PDFProcessor with dummy processing logic."""
    pdf_processor = MagicMock(spec=PDFProcessor)
    pdf_processor.split_text.side_effect = lambda pages: ["chunk1", "chunk2"]
    pdf_processor.create_or_update_vector_store.return_value = True
    return pdf_processor


def test_download_and_process_files_success(mock_s3_manager, mock_pdf_processor):
    """Test successful PDF download and processing."""
    assert download_and_process_files(mock_s3_manager, mock_pdf_processor) is True

    # Ensure files were removed after processing
    assert not os.listdir(mock_s3_manager.local_pdf_folder)


def test_download_and_process_files_download_error(mock_pdf_processor):
    """Test handling of an error during S3 download."""
    s3_manager = MagicMock(spec=S3Manager)
    s3_manager.download_s3_pdf_files.side_effect = Exception("S3 download failed")

    result = download_and_process_files(s3_manager, mock_pdf_processor)
    assert result is False


def test_download_and_process_files_processing_error(mock_s3_manager, mock_pdf_processor):
    """Test error handling during PDF processing."""
    mock_pdf_processor.split_text.side_effect = Exception("PDF processing failed")

    result = download_and_process_files(mock_s3_manager, mock_pdf_processor)
    assert result is False


def test_download_and_process_files_faiss_error(mock_s3_manager, mock_pdf_processor):
    """Test error handling during FAISS vector store update."""
    mock_pdf_processor.create_or_update_vector_store.side_effect = Exception("FAISS update failed")

    result = download_and_process_files(mock_s3_manager, mock_pdf_processor)
    assert result is False


@pytest.fixture
def temp_faiss_folder(tmp_path):
    """Fixture to create a temporary FAISS index folder."""
    folder_path = tmp_path / "faiss_index"
    os.makedirs(folder_path, exist_ok=True)
    (folder_path / "test_file.index").touch()
    return folder_path


def test_clear_faiss_index_folder(temp_faiss_folder):
    """Test clearing FAISS index folder."""
    assert os.path.exists(temp_faiss_folder)
    assert len(os.listdir(temp_faiss_folder)) > 0

    clear_faiss_index_folder(str(temp_faiss_folder))

    # Check if folder exists and is empty after clearing
    assert os.path.exists(temp_faiss_folder)
    assert len(os.listdir(temp_faiss_folder)) == 0


def test_clear_faiss_index_folder_non_existent():
    """Test clearing FAISS index folder when it does not exist."""
    folder_path = "non_existent_folder"
    clear_faiss_index_folder(folder_path)

    assert os.path.exists(folder_path)
    assert len(os.listdir(folder_path)) == 0

    # Cleanup created folder
    shutil.rmtree(folder_path)
