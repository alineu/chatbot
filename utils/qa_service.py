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
from langchain_aws.embeddings import BedrockEmbeddings
from langchain.prompts import PromptTemplate
from utils.faiss_manager import create_or_update_faiss_index
from rank_bm25 import BM25Okapi
from config.logging_config import logger
from utils.text_sanitizers import sanitize_input


class QAService:
    """Handles question answering using FAISS vector search and AWS Bedrock LLM."""

    def __init__(self, region_name, index_folder_path, index_file_name, documents, rag_prompt, embedding_model_id, llm_model_id):
        self.region_name = region_name
        self.index_folder_path = index_folder_path
        self.index_file_name = index_file_name
        self.rag_prompt = rag_prompt
        self.embedding_model_id = embedding_model_id
        self.llm_model_id = llm_model_id
        self.bedrock_client = self._initialize_bedrock_client()
        self.bedrock_embeddings = self._initialize_bedrock_embeddings()
        self.documents = documents
        self.vectorstore = create_or_update_faiss_index(
            self.documents, self.bedrock_embeddings, index_folder_path, index_file_name)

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
        raw_texts = [doc.page_content for doc in self.documents]
        tokenized_corpus = [text.lower().split()
                            for text in raw_texts]  # Tokenize for BM25
        bm25_index = BM25Okapi(tokenized_corpus)

        bm25_scores = bm25_index.get_scores(tokenized_query)
        top_bm25_indices = sorted(
            range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:k]
        bm25_results = [raw_texts[i] for i in top_bm25_indices]
        logger.info(f"bm25 results {bm25_results}")

        faiss_results = [doc.page_content for doc in faiss_results]
        logger.info(f"faiss_results {faiss_results}")

        # Combine results
        combined_results = list(set(faiss_results + bm25_results))

        return combined_results

    def get_titan_streaming_response(self, question: str, conversation_history: list[dict[str, str]] = []):
        """Generates a response using retrieved documents and LLM."""

        question = sanitize_input(question)
        try:

            # Use the following for a concise response
            top_chunks = self.vectorstore.similarity_search(query=question, k=4)
            # TODO: Remove below log for production
            logger.info(
                f"Retrieved Chunks: {[c.page_content for c in top_chunks]}")
            context = " ".join([chunk.page_content for chunk in top_chunks])
            # Use the following for a concise response
            # context = "\n".join(self.hybrid_search(question, k=1))

            # If FAQ-style chunks exist, prioritize them
            faq_chunks = [
                c for c in top_chunks if "?" in c.page_content and ":" in c.page_content]
            if faq_chunks:
                # Use top 2 FAQ-style chunks
                context = " ".join(
                    [chunk.page_content for chunk in faq_chunks[:2]])

            # Prioritize chunks that resemble FAQs
            faq_chunks = [
                c for c in top_chunks if "?" in c.page_content and ":" in c.page_content]

            MAX_MESSAGES = 5  # Keep last 5 messages only to avoid long history
            conversation_context = "\n".join(
                # Keep last 5 messages
                [f"{msg['role']}: {sanitize_input(msg['content'])}" for msg in conversation_history[-MAX_MESSAGES:]]
            )

            # Update the RAG prompt to include conversation history
            prompt = PromptTemplate(template=self.rag_prompt,
                                    input_variables=[
                                        "context", "question", "conversation_context"]
                                    ).format(
                                        context=context,
                                        question=question,
                                        conversation_context=conversation_context
            )

            request_payload = json.dumps({
                "inputText": prompt,
                "textGenerationConfig": {
                    "maxTokenCount": 512,
                    "temperature": 0.5,
                }
            })
            streaming_response = self.bedrock_client.invoke_model_with_response_stream(
                modelId=self.llm_model_id, body=request_payload
            )

            for event in streaming_response['body']:
                chunk = json.loads(event['chunk']['bytes'])

                if 'outputText' in chunk:
                    text_chunk = chunk['outputText']
                    for small_chunk in [text_chunk[i:i+50] for i in range(0, len(text_chunk), 50)]:
                        yield small_chunk

        except Exception as e:
            raise RuntimeError(f"Error in Titan streaming response: {str(e)}")
