import boto3
import streamlit as st
import os
from dotenv import load_dotenv
from langchain_community.embeddings import BedrockEmbeddings
from langchain.llms.bedrock import Bedrock
from langchain.prompts import PromptTemplate
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from utils.logging_config import logger 
from utils.constants import RAG_PROMPT,CHUNK_OVERLAP_SIZE,CHUNK_SIZE,EMBEDDING_MODEL_ID,LLM_MODEL_ID
import json
load_dotenv()

# ali: TODO: tests

class QAService:
    def __init__(self, aws_access_key, aws_secret_access_key, region_name, folder_path, index_file_name):
        self.aws_access_key = aws_access_key
        self.aws_secret_access_key = aws_secret_access_key
        self.region_name = region_name
        self.embedding_model_id = EMBEDDING_MODEL_ID
        self.llm_model_id = LLM_MODEL_ID
        self.folder_path = folder_path
        self.index_file_name = index_file_name
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()
        self.vectorstore=self.load_vector_store()

    def _initialize_bedrock_client(self):
        try:
            logger.info("Initializing Bedrock client...")
            return boto3.client(
                'bedrock-runtime',
                region_name=self.region_name,
                aws_access_key_id=self.aws_access_key,
                aws_secret_access_key=self.aws_secret_access_key
            )
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise

    def _initialize_bedrock_embeddings(self):
        try:
            logger.info("Initializing Bedrock embeddings...")
            return BedrockEmbeddings(model_id=self.embedding_model_id, client=self.bedrock_client)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock embeddings: {str(e)}")
            raise

    def load_vector_store(self):
        try:
            index_file = f"{self.index_file_name}.faiss"
            index_path = os.path.join(self.folder_path, index_file)

            if not os.path.exists(index_path):
                raise FileNotFoundError(f"FAISS index not found at {index_path}. Please ensure the admin has indexed the documents.")
            logger.info(f"Loading FAISS index from {index_path}...")
            return FAISS.load_local(
                index_name=self.index_file_name,
                folder_path=self.folder_path,
                embeddings=self.bedrock_embeddings,
                allow_dangerous_deserialization=True
            )
        except FileNotFoundError as e:
            logger.error(str(e))
            raise
        except Exception as e:
            logger.error(f"Failed to load vector store: {str(e)}")
            raise

    
    def _generate_prompt(self, context: str, question: str):
        # Generate the prompt using the PromptTemplate
        prompt = PromptTemplate(template=RAG_PROMPT, input_variables=["context", "question"])
        return prompt.format(context=context, question=question)

    def get_titan_streaming_response(self, question: str):
        
        top_chunks = self.vectorstore.similarity_search(query=question, k=5)            
        context = " ".join([chunk.page_content for chunk in top_chunks])         
        prompt = self._generate_prompt(context, question)
        # Format the request payload using the model's native structure
        native_request = {
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 4096,
                "temperature": 0.2,
            },
        }

        # Convert the request payload to JSON
        request = json.dumps(native_request)

        try:
            # Start the response stream from the model
            streaming_response = self.bedrock_client.invoke_model_with_response_stream(
                modelId=self.llm_model_id, body=request
            )

            # Initialize the response text to be returned incrementally
            response_text = ""

            # Handle the stream of chunks
            for event in streaming_response['body']:
                chunk = json.loads(event['chunk']['bytes'])

                # Check if the chunk contains output text and append it to the response
                if 'outputText' in chunk:
                    response_text += chunk['outputText']
                    yield response_text  # Yield partial responses as they arrive                    

        except Exception as e:
            logger.error(f"Error in Titan streaming response: {str(e)}")
            raise
    
    
class PDFProcessor:
    def __init__(self, aws_access_key, aws_secret_key,region_name, folder_path, index_file_name):
        self.aws_access_key = aws_access_key
        self.aws_secret_key = aws_secret_key
        self.region_name = region_name
        self.embedding_model_id = EMBEDDING_MODEL_ID
        self.folder_path = folder_path
        self.index_file_name = index_file_name
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()        

    def _initialize_bedrock_client(self):
        try:
            logger.info("Initializing Bedrock client for PDFProcessor...")
            return boto3.client(
                'bedrock-runtime',
                region_name=self.region_name,
                aws_access_key_id=self.aws_access_key,
                aws_secret_access_key=self.aws_secret_key
            )
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise

    def _initialize_bedrock_embeddings(self):
        try:
            logger.info("Initializing Bedrock embeddings for PDFProcessor...")
            return BedrockEmbeddings(model_id=self.embedding_model_id, client=self.bedrock_client)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock embeddings: {str(e)}")
            raise

    def create_folder(self, folder_path):
        try:
            if not os.path.exists(folder_path):
                os.makedirs(folder_path)
                logger.info(f"Created folder: {folder_path}")
            return folder_path
        except Exception as e:
            logger.error(f"Error creating folder {folder_path}: {str(e)}")
            raise

    def split_text(self, pages):
        try:
            logger.info(f"Splitting text into chunks of size {CHUNK_SIZE} with overlap of {CHUNK_OVERLAP_SIZE}...")
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP_SIZE)
            docs = text_splitter.split_documents(pages)
            logger.info(f"Successfully split text into {len(docs)} chunks.")
            return docs
        except Exception as e:
            logger.error(f"Error splitting text: {str(e)}")
            raise

    def create_or_update_vector_store(self, documents):
        try:
            try:
                logger.info("Loading existing vector store...")
                vectorstore = FAISS.load_local(index_name=self.index_file_name, folder_path=self.folder_path, embeddings=self.bedrock_embeddings)
            except Exception:
                logger.warning("No existing vector store found. Creating a new one.")
                vectorstore = FAISS.from_documents(documents, self.bedrock_embeddings)

            logger.info("Adding documents to vector store...")
            vectorstore.add_documents(documents)

            try:
                logger.info("Saving vector store...")
                vectorstore.save_local(index_name=self.index_file_name, folder_path=self.folder_path)
                logger.info("Vector store saved successfully.")
            except Exception as e:
                logger.error(f"Error saving FAISS index: {str(e)}")
                return False
            return True
        except Exception as e:
            logger.error(f"Error processing vector store: {str(e)}")
            raise
