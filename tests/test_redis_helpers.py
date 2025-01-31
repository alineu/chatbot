import pytest
import json
from unittest.mock import patch
# Assuming this is your module name
from utils.redis_helpers import get_user_session, save_user_session, UserSession


@pytest.fixture
def mock_redis_client():
    with patch("utils.redis_helpers.redis_client") as mock_client:
        yield mock_client


def test_get_user_session_existing(mock_redis_client):
    user_id = "user123"
    session_data = {
        "user_id": user_id,
        "conversation_history": [{"role": "user", "content": "Hello"}],
        "current_context": "greeting"
    }

    # Mock Redis `get` to return a JSON string
    mock_redis_client.get.return_value = json.dumps(session_data)

    session = get_user_session(user_id)

    assert session.user_id == user_id
    assert session.conversation_history == [
        {"role": "user", "content": "Hello"}]
    assert session.current_context == "greeting"
    mock_redis_client.get.assert_called_once_with(user_id)


def test_get_user_session_new(mock_redis_client):
    user_id = "new_user"

    # Mock Redis `get` to return None (no existing session)
    mock_redis_client.get.return_value = None

    session = get_user_session(user_id)

    assert session.user_id == user_id
    assert session.conversation_history == []
    assert session.current_context == ""  # Default context
    mock_redis_client.get.assert_called_once_with(user_id)


def test_save_user_session(mock_redis_client):
    session = UserSession(
        user_id="user123",
        conversation_history=[
            {"role": "assistant", "content": "How can I help you?"}],
        current_context="support"
    )

    save_user_session(session)

    # Ensure Redis `set` was called with correct arguments
    mock_redis_client.set.assert_called_once_with(
        "user123", json.dumps(session.model_dump())
    )
