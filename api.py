from flask import Flask, request
from flask_cors import CORS
from flask_limiter import Limiter
from auth.keycloak.initialize import validate_auth_token
from services.initialization import qa_service
from services.chatbot_service import stream_response_with_notice
from config.logging_config import logger

app = Flask(__name__)
CORS(app)

limiter = Limiter(
    key_func=lambda: request.args.get("user_id"),
    app=app,
    default_limits=["4/second"]
)


@app.route("/chat", methods=["GET"])
# @validate_auth_token(required_roles=['APPLICANT'])
@limiter.limit("4/second")
def pdf_chat_streaming():
    """Chatbot endpoint for streaming AI-generated responses."""
    return stream_response_with_notice(qa_service)


if __name__ == "__main__":
    logger.info("Starting the PDF chatbot API server...")
    app.run(host="0.0.0.0", port=8000)
