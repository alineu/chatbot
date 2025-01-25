import shutil
import os
from utils.logging_config import logger

def clear_faiss_index_folder(folder_path: str):
    """
    Ensures the FAISS index folder is empty by deleting all contents.
    If the folder does not exist, it will be created.
    """
    try:
        if os.path.exists(folder_path):
            # Delete all files and subdirectories in the folder
            shutil.rmtree(folder_path)
            logger.info(f"Cleared FAISS index folder: {folder_path}")

        # Recreate an empty folder
        os.makedirs(folder_path, exist_ok=True)
        logger.info(f"FAISS index folder ready: {folder_path}")

    except Exception as e:
        logger.error(f"Error clearing FAISS index folder: {e}")