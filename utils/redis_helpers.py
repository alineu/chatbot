import redis
from pydantic import BaseModel
from typing import List, Dict
import json

# Initialize Redis client
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Define a Pydantic model for user sessions


class UserSession(BaseModel):
    user_id: str
    # List of {"role": "user/assistant", "content": "message"}
    conversation_history: List[Dict[str, str]]
    current_context: str  # Current topic or intent of the conversation

# Function to retrieve a user session from Redis


def get_user_session(user_id: str) -> UserSession:
    session_data = redis_client.get(user_id)
    if session_data:
        return UserSession(**json.loads(session_data))
    else:
        # Create a new session if it doesn't exist
        return UserSession(user_id=user_id, conversation_history=[], current_context="")

# Function to save a user session to Redis


def save_user_session(user_session: UserSession):
    redis_client.set(user_session.user_id,
                     json.dumps(user_session.model_dump()))
