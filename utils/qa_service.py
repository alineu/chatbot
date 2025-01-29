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
import os
import pickle
from langchain_aws.embeddings import BedrockEmbeddings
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
        # Load FAISS index
        self.vectorstore = load_faiss_index(self.index_folder_path, self.index_file_name, self.bedrock_embeddings)

        # Load BM25 index
        bm25_path = os.path.join(index_folder_path, f"{index_file_name}_bm25.pkl")
        raw_text_path = os.path.join(index_folder_path, f"{index_file_name}_raw.pkl")

        if os.path.exists(bm25_path) and os.path.exists(raw_text_path):
            with open(bm25_path, "rb") as f:
                self.bm25_index = pickle.load(f)
            with open(raw_text_path, "rb") as f:
                self.raw_documents = pickle.load(f)
        else:
            raise RuntimeError("BM25 index or raw text file not found!")

    def _initialize_bedrock_client(self):
        """Initialize AWS Bedrock client for LLM interaction."""
        return boto3.client('bedrock-runtime', region_name=self.region_name)

    def _initialize_bedrock_embeddings(self):
        """Retrieve Bedrock embeddings for LLM interaction."""
        return BedrockEmbeddings(region_name=self.region_name, model_id=self.embedding_model_id, client=self.bedrock_client)    
    
    def hybrid_search(self, query: str, k: int = 3):
        """Hybrid retrieval using FAISS + BM25."""
        
        # FAISS retrieval (semantic search)
        faiss_results = self.vectorstore.similarity_search(query, k=k)
        
        # BM25 retrieval (keyword search)
        tokenized_query = query.lower().split()
        bm25_scores = self.bm25_index.get_scores(tokenized_query)
        top_bm25_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:k]
        bm25_results = [self.raw_documents[i] for i in top_bm25_indices]

        # Combine results
        combined_results = list(set([doc.page_content for doc in faiss_results] + bm25_results))
        return combined_results
    
        
    def get_titan_streaming_response(self, question: str, conversation_history: list[dict[str, str]]=[]):
        """Generates a response using retrieved documents and LLM."""

        try:
            
            # Use the following for a concise response
            context = " ".join([chunk.page_content for chunk in self.vectorstore.similarity_search(query=question, k=1)])
            # Use the following for a concise response
            # context = "\n".join(self.hybrid_search(question, k=1))            
                
            # Include conversation history in the context
            conversation_context = "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history])
            
            # Update the RAG prompt to include conversation history
            prompt = PromptTemplate(template=self.rag_prompt, 
                                    input_variables=["context", "question", "conversation_context"]
                                    ).format(
                                        context=context, 
                                        question=question, 
                                        conversation_context=conversation_context
                                        )

            request_payload = json.dumps({
                "inputText": prompt,
                "textGenerationConfig": {
                    "maxTokenCount": 4096,
                    "temperature": 0.1,
                }
            })
            streaming_response = self.bedrock_client.invoke_model_with_response_stream(
                modelId=self.llm_model_id, body=request_payload
            )            

            for event in streaming_response['body']:
                chunk = json.loads(event['chunk']['bytes'])
                
                if 'outputText' in chunk:
                    text_chunk = chunk['outputText']
                    for small_chunk in [text_chunk[i:i+10] for i in range(0, len(text_chunk), 10)]:
                        yield small_chunk

        except Exception as e:
            raise RuntimeError(f"Error in Titan streaming response: {str(e)}")
