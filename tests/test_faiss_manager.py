# import pytest
# from unittest.mock import patch, MagicMock
# from utils.faiss_manager import clear_faiss_index_folder, load_faiss_index, create_or_update_faiss_index
# import os

# @pytest.fixture
# def mock_embeddings():
#     return MagicMock()

# def test_clear_faiss_index_folder(tmp_path):
#     """Test clearing and recreating FAISS index folder."""
#     folder_path = tmp_path / "faiss_index"
#     folder_path.mkdir()

#     clear_faiss_index_folder(str(folder_path))
#     assert os.path.exists(folder_path)  # Folder should be recreated

# def test_load_faiss_index_success(mock_embeddings, tmp_path):
#     """Test loading an existing FAISS index."""
#     index_folder = tmp_path / "index"
#     index_folder.mkdir()
#     (index_folder / "test_index.faiss").touch()

#     with patch("utils.faiss_manager.FAISS.load_local", return_value=MagicMock()):
#         vectorstore = load_faiss_index(str(index_folder), "test_index", mock_embeddings)
#         assert vectorstore is not None

# def test_load_faiss_index_failure(mock_embeddings, tmp_path):
#     """Test failure when FAISS index does not exist."""
#     with pytest.raises(FileNotFoundError):
#         load_faiss_index(str(tmp_path), "non_existent_index", mock_embeddings)

# def test_create_or_update_faiss_index(mock_embeddings, tmp_path):
#     """Test FAISS index creation or update."""
#     index_folder = tmp_path / "index"
#     index_folder.mkdir()

#     documents = ["doc1", "doc2"]
#     with patch("utils.faiss_manager.FAISS.from_documents") as mock_faiss:
#         create_or_update_faiss_index(documents, mock_embeddings, str(index_folder), "test_index")
#         mock_faiss.assert_called_once()
import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import shutil
import pickle
from utils.faiss_manager import clear_faiss_index_folder, load_faiss_index, create_or_update_faiss_index

# Mock classes for FAISS and BM25Okapi
class MockFAISS:
    @staticmethod
    def from_documents(documents, embeddings):
        return MockFAISS()

    def add_documents(self, documents):
        pass

    def save_local(self, index_name, folder_path):
        pass

    @staticmethod
    def load_local(index_name, folder_path, embeddings, allow_dangerous_deserialization):
        return MockFAISS()

class MockBM25Okapi:
    def __init__(self, tokenized_corpus):
        pass

class TestFAISSFunctions(unittest.TestCase):

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.shutil.rmtree')
    @patch('utils.faiss_manager.os.makedirs')
    @patch('utils.faiss_manager.logger')
    def test_clear_faiss_index_folder_success(self, mock_logger, mock_makedirs, mock_rmtree, mock_exists):
        # Mock os.path.exists to return True (folder exists)
        mock_exists.return_value = True

        # Call the function
        folder_path = "/fake/path"
        clear_faiss_index_folder(folder_path)

        # Assertions
        mock_exists.assert_called_once_with(folder_path)
        mock_rmtree.assert_called_once_with(folder_path)
        mock_makedirs.assert_called_once_with(folder_path, exist_ok=True)
        mock_logger.info.assert_any_call(f"Cleared FAISS index folder: {folder_path}")
        mock_logger.info.assert_any_call(f"FAISS index folder ready: {folder_path}")

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.shutil.rmtree')
    @patch('utils.faiss_manager.os.makedirs')
    @patch('utils.faiss_manager.logger')
    def test_clear_faiss_index_folder_error(self, mock_logger, mock_makedirs, mock_rmtree, mock_exists):
        # Mock os.path.exists to return True (folder exists)
        mock_exists.return_value = True
        # Mock shutil.rmtree to raise an exception
        mock_rmtree.side_effect = Exception("Failed to delete folder")

        # Call the function and expect an exception
        folder_path = "/fake/path"
        with self.assertRaises(Exception):
            clear_faiss_index_folder(folder_path)

        # Assertions
        mock_exists.assert_called_once_with(folder_path)
        mock_rmtree.assert_called_once_with(folder_path)
        mock_logger.error.assert_called_once_with(f"Error clearing FAISS index folder: Failed to delete folder")

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.logger')
    def test_load_faiss_index_success(self, mock_logger, mock_exists):
        # Mock os.path.exists to return True (index exists)
        mock_exists.return_value = True

        # Call the function
        index_folder_path = "/fake/path"
        index_file_name = "index"
        embeddings = MagicMock()
        result = load_faiss_index(index_folder_path, index_file_name, embeddings)

        # Assertions
        mock_exists.assert_called_once_with(os.path.join(index_folder_path, f"{index_file_name}.faiss"))
        self.assertIsInstance(result, MockFAISS)

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.logger')
    def test_load_faiss_index_not_found(self, mock_logger, mock_exists):
        # Mock os.path.exists to return False (index does not exist)
        mock_exists.return_value = False

        # Call the function and expect FileNotFoundError
        index_folder_path = "/fake/path"
        index_file_name = "index"
        embeddings = MagicMock()
        with self.assertRaises(FileNotFoundError):
            load_faiss_index(index_folder_path, index_file_name, embeddings)

        # Assertions
        mock_exists.assert_called_once_with(os.path.join(index_folder_path, f"{index_file_name}.faiss"))

    @patch('utils.faiss_manager.load_faiss_index')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.pickle.dump')
    @patch('utils.faiss_manager.BM25Okapi', new=MockBM25Okapi)
    @patch('utils.faiss_manager.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_create_or_update_faiss_index_new_index(self, mock_open_file, mock_logger, mock_pickle_dump, mock_load_faiss_index):
        # Mock load_faiss_index to raise an exception (simulate no existing index)
        mock_load_faiss_index.side_effect = Exception("Index not found")

        # Call the function
        documents = [MagicMock(page_content="doc1"), MagicMock(page_content="doc2")]
        embeddings = MagicMock()
        index_folder_path = "/fake/path"
        index_file_name = "index"
        create_or_update_faiss_index(documents, embeddings, index_folder_path, index_file_name)

        # Assertions
        mock_load_faiss_index.assert_called_once_with(index_folder_path, index_file_name, embeddings)
        mock_logger.warning.assert_called_once_with("No existing vector store found. Creating a new one.")
        mock_pickle_dump.assert_any_call(["doc1", "doc2"], mock_open_file.return_value)  # Check raw text dump
        mock_pickle_dump.assert_any_call(MockBM25Okapi([]), mock_open_file.return_value)  # Check BM25 dump
        mock_logger.info.assert_called_once_with("FAISS vector store and BM25 index saved successfully.")

    @patch('utils.faiss_manager.load_faiss_index')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.pickle.dump')
    @patch('utils.faiss_manager.BM25Okapi', new=MockBM25Okapi)
    @patch('utils.faiss_manager.logger')
    @patch('builtins.open', new_callable=mock_open)
    def test_create_or_update_faiss_index_existing_index(self, mock_open_file, mock_logger, mock_pickle_dump, mock_load_faiss_index):
        # Mock load_faiss_index to return a valid FAISS index
        mock_load_faiss_index.return_value = MockFAISS()

        # Call the function
        documents = [MagicMock(page_content="doc1"), MagicMock(page_content="doc2")]
        embeddings = MagicMock()
        index_folder_path = "/fake/path"
        index_file_name = "index"
        create_or_update_faiss_index(documents, embeddings, index_folder_path, index_file_name)

        # Assertions
        mock_load_faiss_index.assert_called_once_with(index_folder_path, index_file_name, embeddings)
        mock_logger.info.assert_any_call("Loading existing FAISS vector store...")
        mock_pickle_dump.assert_any_call(["doc1", "doc2"], mock_open_file.return_value)  # Check raw text dump
        mock_pickle_dump.assert_any_call(MockBM25Okapi([]), mock_open_file.return_value)  # Check BM25 dump
        mock_logger.info.assert_called_with("FAISS vector store and BM25 index saved successfully.")

if __name__ == '__main__':
    unittest.main()