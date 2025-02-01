import unittest
from unittest.mock import patch, MagicMock
import os
from utils.faiss_manager import clear_faiss_index_folder, load_faiss_index, create_or_update_faiss_index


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


class TestFaissManager(unittest.TestCase):

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.shutil.rmtree')
    @patch('utils.faiss_manager.os.makedirs')
    @patch('utils.faiss_manager.logger')
    def test_clear_faiss_index_folder_success(self, mock_logger, mock_makedirs, mock_rmtree, mock_exists):
        mock_exists.return_value = True

        folder_path = "/fake/path"
        clear_faiss_index_folder(folder_path)

        mock_exists.assert_called_once_with(folder_path)
        mock_rmtree.assert_called_once_with(folder_path)
        mock_makedirs.assert_called_once_with(folder_path, exist_ok=True)
        mock_logger.info.assert_any_call(
            f"Cleared FAISS index folder: {folder_path}")
        mock_logger.info.assert_any_call(
            f"FAISS index folder ready: {folder_path}")

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.shutil.rmtree')
    @patch('utils.faiss_manager.os.makedirs')
    @patch('utils.faiss_manager.logger')
    def test_clear_faiss_index_folder_error(self, mock_logger, mock_makedirs, mock_rmtree, mock_exists):
        mock_exists.return_value = True
        mock_rmtree.side_effect = Exception("Failed to delete folder")

        folder_path = "/fake/path"
        with self.assertRaises(Exception):
            clear_faiss_index_folder(folder_path)

        mock_exists.assert_called_once_with(folder_path)
        mock_rmtree.assert_called_once_with(folder_path)
        mock_logger.error.assert_called_once_with(
            f"Error clearing FAISS index folder: Failed to delete folder")

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.logger')
    def test_load_faiss_index_success(self, mock_logger, mock_exists):
        mock_exists.return_value = True

        index_folder_path = "/fake/path"
        index_file_name = "index"
        embeddings = MagicMock()
        result = load_faiss_index(
            index_folder_path, index_file_name, embeddings)

        mock_exists.assert_called_once_with(os.path.join(
            index_folder_path, f"{index_file_name}.faiss"))
        self.assertIsInstance(result, MockFAISS)

    @patch('utils.faiss_manager.os.path.exists')
    @patch('utils.faiss_manager.logger')
    def test_load_faiss_index_not_found(self, mock_logger, mock_exists):
        mock_exists.return_value = False

        index_folder_path = "/fake/path"
        index_file_name = "index"
        embeddings = MagicMock()
        with self.assertRaises(FileNotFoundError):
            load_faiss_index(index_folder_path, index_file_name, embeddings)

        mock_exists.assert_called_once_with(os.path.join(
            index_folder_path, f"{index_file_name}.faiss"))

    @patch('utils.faiss_manager.load_faiss_index')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.logger')
    def test_create_or_update_faiss_index_new_index(self, mock_logger, mock_load_faiss_index):
        mock_load_faiss_index.side_effect = Exception("Index not found")

        documents = [MagicMock()]
        embeddings = MagicMock()
        index_folder_path = "/fake/path"
        index_file_name = "index"
        result = create_or_update_faiss_index(
            documents, embeddings, index_folder_path, index_file_name)

        mock_load_faiss_index.assert_called_once_with(
            index_folder_path, index_file_name, embeddings)
        mock_logger.warning.assert_called_once_with(
            "No existing vector store found. Creating a new one.")
        self.assertIsInstance(result, MockFAISS)

    @patch('utils.faiss_manager.load_faiss_index')
    @patch('utils.faiss_manager.FAISS', new=MockFAISS)
    @patch('utils.faiss_manager.logger')
    def test_create_or_update_faiss_index_existing_index(self, mock_logger, mock_load_faiss_index):
        mock_load_faiss_index.return_value = MockFAISS()

        documents = [MagicMock()]
        embeddings = MagicMock()
        index_folder_path = "/fake/path"
        index_file_name = "index"
        result = create_or_update_faiss_index(
            documents, embeddings, index_folder_path, index_file_name)

        mock_load_faiss_index.assert_called_once_with(
            index_folder_path, index_file_name, embeddings)
        mock_logger.info.assert_called_once_with(
            "Loading existing FAISS vector store...")
        self.assertIsInstance(result, MockFAISS)


if __name__ == '__main__':
    unittest.main()
