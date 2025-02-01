import pytest
import json
from unittest.mock import MagicMock, patch
from services.qa_service import QAService  # Assuming this is the module name
from utils.faiss_manager import create_or_update_faiss_index
from langchain.schema import Document


@pytest.fixture
def mock_bedrock_client():
    client = MagicMock()
    client.invoke_model_with_response_stream.return_value = {"body": [{"chunk": {"bytes": json.dumps(
        {"outputText": "mocked response part 1"})}}, {"chunk": {"bytes": json.dumps({"outputText": "mocked response part 2"})}}]}
    return client


@pytest.fixture
def mock_faiss_index():
    mock_vectorstore = MagicMock()
    mock_vectorstore.similarity_search.return_value = [Document(
        page_content="mocked document content"), Document(page_content="another mocked document content")]
    return mock_vectorstore


@pytest.fixture
def mock_documents():
    return [Document(page_content="This is a test document."), Document(page_content="Another test document.")]


@pytest.fixture
def qa_service(mock_bedrock_client, mock_faiss_index, mock_documents):
    with patch("services.qa_service.boto3.client", return_value=mock_bedrock_client), \
            patch("services.qa_service.create_or_update_faiss_index", return_value=mock_faiss_index):
        return QAService(
            region_name="us-east-1",
            index_folder_path="test_path",
            index_file_name="test_index",
            documents=mock_documents,
            rag_prompt="Context: {context} \n Question: {question} \n History: {conversation_context}",
            embedding_model_id="test_embedding_model",
            llm_model_id="test_llm_model"
        )


def test_hybrid_search(qa_service):
    query = "test query"
    results = qa_service.hybrid_search(query)
    assert isinstance(results, list)
    # Ensure results contain expected number of documents
    assert len(results) > 0
    assert "mocked document content" in results


def test_get_titan_streaming_response(qa_service):
    question = "What is AI?"
    response_generator = qa_service.get_titan_streaming_response(question)
    response = "".join(response_generator)
    assert "mocked response" in response


def test_initialize_bedrock_client(mock_documents):
    with patch("services.qa_service.boto3.client") as mock_boto_client, \
            patch("utils.faiss_manager.load_faiss_index", side_effect=FileNotFoundError), \
            patch("utils.faiss_manager.FAISS.from_documents", return_value=MagicMock()):
        service = QAService("us-east-1", "test_path", "test_index", mock_documents,
                            "test_prompt", "test_embedding_model", "test_llm_model")
        assert service.bedrock_client == mock_boto_client.return_value


def test_initialize_bedrock_embeddings(mock_documents):
    with patch("services.qa_service.BedrockEmbeddings") as mock_bedrock_embeddings, \
            patch("utils.faiss_manager.load_faiss_index", side_effect=FileNotFoundError), \
            patch("utils.faiss_manager.FAISS.from_documents", return_value=MagicMock()):
        service = QAService("us-east-1", "test_path", "test_index", mock_documents,
                            "test_prompt", "test_embedding_model", "test_llm_model")
        assert service.bedrock_embeddings == mock_bedrock_embeddings.return_value
