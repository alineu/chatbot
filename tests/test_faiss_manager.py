import pytest
from unittest.mock import patch, MagicMock
from utils.faiss_manager import clear_faiss_index_folder, load_faiss_index, create_or_update_faiss_index
import os

@pytest.fixture
def mock_embeddings():
    return MagicMock()

def test_clear_faiss_index_folder(tmp_path):
    """Test clearing and recreating FAISS index folder."""
    folder_path = tmp_path / "faiss_index"
    folder_path.mkdir()

    clear_faiss_index_folder(str(folder_path))
    assert os.path.exists(folder_path)  # Folder should be recreated

def test_load_faiss_index_success(mock_embeddings, tmp_path):
    """Test loading an existing FAISS index."""
    index_folder = tmp_path / "index"
    index_folder.mkdir()
    (index_folder / "test_index.faiss").touch()

    with patch("utils.faiss_manager.FAISS.load_local", return_value=MagicMock()):
        vectorstore = load_faiss_index(str(index_folder), "test_index", mock_embeddings)
        assert vectorstore is not None

def test_load_faiss_index_failure(mock_embeddings, tmp_path):
    """Test failure when FAISS index does not exist."""
    with pytest.raises(FileNotFoundError):
        load_faiss_index(str(tmp_path), "non_existent_index", mock_embeddings)

def test_create_or_update_faiss_index(mock_embeddings, tmp_path):
    """Test FAISS index creation or update."""
    index_folder = tmp_path / "index"
    index_folder.mkdir()

    documents = ["doc1", "doc2"]
    with patch("utils.faiss_manager.FAISS.from_documents") as mock_faiss:
        create_or_update_faiss_index(documents, mock_embeddings, str(index_folder), "test_index")
        mock_faiss.assert_called_once()
