import time
from flask import request, jsonify, Response
from utils.text_sanitizers import detect_malicious_query
from utils.redis_helpers import get_user_session, save_user_session

def process_chat_request(qa_service):
    """
    Handles incoming chat requests and generates responses using RAG.
    """
    query = request.args.get("query", None)
    user_id = request.args.get("user_id", None)

    if not query or not user_id:
        return jsonify({"error": "Missing required parameters (query, user_id)"}), 400

    if detect_malicious_query(query):
        return jsonify({"error": "Your query contains unsafe instructions and cannot be processed."}), 400

    user_session = get_user_session(user_id)
    answer_stream = qa_service.get_titan_streaming_response(query, user_session.conversation_history)

    response_buffer = []

    def stream():
        for chunk in answer_stream:
            response_buffer.append(chunk)
            for small_chunk in [chunk[i:i+10] for i in range(0, len(chunk), 10)]:
                yield small_chunk
                time.sleep(0.02)

        full_response = "".join(response_buffer)
        user_session.conversation_history.append({"role": "user", "content": query})
        user_session.conversation_history.append({"role": "assistant", "content": full_response})
        save_user_session(user_session)

    return Response(stream())
