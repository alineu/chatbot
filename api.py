from flask import Flask, request
from flask_cors import CORS
from flask_limiter import Limiter
from auth.keycloak.initialize import validate_auth_token
from services.initialization import qa_service
from services.chatbot_service import process_chat_request
from config.logging_config import logger
import os

# ------------------------------- Flask App ---------------------------------

app = Flask(__name__)
CORS(app)

# ------------------------------- Rate limiter ---------------------------------
IS_TEST_ENV = os.getenv("TEST_ENV", "false").lower() == "true"

if not IS_TEST_ENV:
    limiter = Limiter(
        key_func=lambda: request.args.get("user_id"),
        app=app,
        default_limits=["4/second"]
    )
else:
    limiter = None  # Completely disable rate limiting in tests
# ----------------------------- API Endpoints ---------------------------------

@app.route("/chat", methods=["GET"])
@validate_auth_token(required_roles=['APPLICANT'])
@limiter.limit("4/second")
def pdf_chat_streaming():
    """Chatbot endpoint for streaming AI-generated responses."""
    return process_chat_request(qa_service)

# ----------------------------- Application Entry -----------------------------
if __name__ == "__main__":
    logger.info("Starting the PDF chatbot API server...")
    app.run(host="0.0.0.0", port=8000)
