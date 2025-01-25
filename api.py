from fastapi import FastAPI, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
from handler.data_ingestion import QAService
from langchain_community.document_loaders import PyPDFLoader
from utils.faiss_manager import clear_faiss_index_folder
from utils.s3_manager import FileManager
from utils.logging_config import logger
from handler.data_ingestion import PDFProcessor

# ali: TODO: tests
load_dotenv()

app = FastAPI(
    title="PDF Chatbot",
    description="PDF Chatbot",
    version="1.0.0",
    openapi_url="/openapi.json",
    openapi_tags="",
    docs_url="/",
    redoc_url=None,
)

class ChatModel(BaseModel):
    user_message: str
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


region_name = os.getenv("REGION_NAME") 
index_folder_path = os.getenv("INDEX_FOLDER_PATH")
index_file_name = os.getenv("INDEX_FILE_NAME")
    

if not all([index_folder_path, region_name, index_file_name]):   
    raise ValueError("Required environment variables are missing.")

# Indexing
def download_and_process_files():
    """Download and process files from FMS."""        
    file_manager = FileManager()
    try:
        file_manager.download_s3_pdf_files()
    except Exception as e:
        logger.error(f"Error in downloading files: {e}")
        return False

    all_documents = []
    pdf_files = [f for f in os.listdir(file_manager.local_pdf_folder) if f.endswith('.pdf')]
    processor = PDFProcessor(region_name, index_folder_path, index_file_name)

    for pdf_file in pdf_files:
        saved_file_path = os.path.join(file_manager.local_pdf_folder, pdf_file)
        loader = PyPDFLoader(saved_file_path)
        try:
            pages = loader.load_and_split()
            logger.info(f"Total Pages in {pdf_file}: {len(pages)}")                
            documents = processor.split_text(pages)
            all_documents.extend(documents)
        except Exception as e:
            logger.error(f"Error loading or processing {pdf_file}: {e}")
            return False

    try:
        result = processor.create_or_update_vector_store(all_documents)
        for file in pdf_files:
            file_path = os.path.join(file_manager.local_pdf_folder, file)              
            os.remove(file_path)
            logger.info(f"{file_path} file has been removed.")               
       
    except Exception as e:
        logger.error(f"Error in creating or updating vector store: {e}")
        return False
    
    return result

clear_faiss_index_folder(index_folder_path)        
download_and_process_files()

qa_service = QAService(region_name, index_folder_path, index_file_name)

@app.get("/chat", tags=["PDF Chatbot Streaming"])
async def pdf_chat_streaming(query: str):
    answer_stream = qa_service.get_titan_streaming_response(query)   
    return StreamingResponse(answer_stream, media_type="text/plain")



