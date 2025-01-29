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
import json
from langchain_community.embeddings import BedrockEmbeddings
from langchain.prompts import PromptTemplate
from utils.faiss_manager import load_faiss_index

class QAService:
    """Handles question answering using FAISS vector search and AWS Bedrock LLM."""

    def __init__(self, region_name, index_folder_path, index_file_name, rag_prompt, embedding_model_id, llm_model_id):
        self.region_name = region_name
        self.index_folder_path = index_folder_path
        self.index_file_name = index_file_name
        self.rag_prompt = rag_prompt
        self.embedding_model_id = embedding_model_id
        self.llm_model_id = llm_model_id
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()
        self.vectorstore = load_faiss_index(self.index_folder_path, self.index_file_name, self.bedrock_embeddings)

    def _initialize_bedrock_client(self):
        """Initialize AWS Bedrock client for LLM interaction."""
        return boto3.client('bedrock-runtime', region_name=self.region_name)

    def _initialize_bedrock_embeddings(self):
        """Retrieve Bedrock embeddings for LLM interaction."""
        return BedrockEmbeddings(region_name=self.region_name, model_id=self.embedding_model_id, client=self.bedrock_client)

    def get_titan_streaming_response(self, question: str):
        """Generates a response using retrieved documents and LLM."""
        top_chunks = self.vectorstore.similarity_search(query=question, k=2)   
        context = " ".join([chunk.page_content for chunk in top_chunks])
        prompt = PromptTemplate(template=self.rag_prompt, input_variables=["context", "question"]).format(
            context=context, question=question
        )

        request_payload = json.dumps({
            "inputText": prompt,
            "textGenerationConfig": {
                "maxTokenCount": 500,  # Reduce response length
                "temperature": 0.1,  # Less randomness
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
            raise RuntimeError(f"Error in Titan streaming response: {str(e)}")
