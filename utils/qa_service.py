"""
QA Service Module

Provides a question-answering service using FAISS-based retrieval augmented generation (RAG) 
with AWS Bedrock LLM for response generation.

Classes:
    - QAService: Handles vector store operations and response generation.

Dependencies:
    - boto3: AWS SDK for Python.
    - langchain_community: Handles embeddings and FAISS vector store.
    - FAISS: Used for semantic search and retrieval.
"""

import boto3
import os
import json
from langchain_community.embeddings import BedrockEmbeddings
from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import FAISS
from config.logging_config import logger 
from config.constants import RAG_PROMPT, EMBEDDING_MODEL_ID, LLM_MODEL_ID

class QAService:
    """
    Provides a question-answering service using an FAISS vector store and AWS Bedrock LLM.
    """

    def __init__(self, region_name, index_folder_path, index_file_name):
        """
        Initialize the QAService.

        Args:
            region_name (str): AWS region for Bedrock.
            index_folder_path (str): Path to FAISS index files.
            index_file_name (str): Name of FAISS index file.
        """
        self.region_name = region_name
        self.embedding_model_id = EMBEDDING_MODEL_ID
        self.llm_model_id = LLM_MODEL_ID
        self.index_folder_path = index_folder_path
        self.index_file_name = index_file_name
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()
        self.vectorstore = self.load_vector_store()

    def _initialize_bedrock_client(self):
        """Initialize AWS Bedrock client for LLM interaction."""
        try:
            logger.info("Initializing Bedrock client...")
            return boto3.client('bedrock-runtime', region_name=self.region_name)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock client: {str(e)}")
            raise

    def _initialize_bedrock_embeddings(self):
        """Retrieve Bedrock embeddings for LLM interaction."""
        try:
            logger.info("Initializing Bedrock embeddings...")
            return BedrockEmbeddings(model_id=self.embedding_model_id, client=self.bedrock_client)
        except Exception as e:
            logger.error(f"Failed to initialize Bedrock embeddings: {str(e)}")
            raise

    def load_vector_store(self):
        """Load FAISS vector store from disk."""
        try:
            index_file = f"{self.index_file_name}.faiss"
            index_path = os.path.join(self.index_folder_path, index_file)

            if not os.path.exists(index_path):
                raise FileNotFoundError(f"FAISS index not found at {index_path}. Ensure admin indexed the documents.")
            
            logger.info(f"Loading FAISS index from {index_path}...")
            return FAISS.load_local(
                index_name=self.index_file_name, 
                folder_path=self.index_folder_path, 
                embeddings=self.bedrock_embeddings,
                allow_dangerous_deserialization=True
            )
        except FileNotFoundError as e:
            logger.error(str(e))
            raise
        except Exception as e:
            logger.error(f"Failed to load vector store: {str(e)}")
            raise

    def get_titan_streaming_response(self, question: str):
        """
        Generates a response by retrieving relevant documents and sending them to an LLM.

        Args:
            question (str): The user's query.

        Returns:
            StreamingResponse: Response stream from the Titan model.
        """
        top_chunks = self.vectorstore.similarity_search(query=question, k=2)            
        context = " ".join([chunk.page_content for chunk in top_chunks])         
        prompt = PromptTemplate(template=RAG_PROMPT, input_variables=["context", "question"]).format(context=context, question=question)

        request_payload = json.dumps({
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 4096,
                "temperature": 0.2,
            }
        })

        try:
            streaming_response = self.bedrock_client.invoke_model_with_response_stream(
                modelId=self.llm_model_id, body=request_payload
            )

            response_text = ""
            for event in streaming_response['body']:
                chunk = json.loads(event['chunk']['bytes'])
                if 'outputText' in chunk:
                    response_text += chunk['outputText']
                    yield response_text  

        except Exception as e:
            logger.error(f"Error in Titan streaming response: {str(e)}")
            raise
