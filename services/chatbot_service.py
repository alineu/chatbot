import time
from flask import request, jsonify, Response
from utils.text_sanitizers import clean_response, detect_malicious_query, handle_edge_cases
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

    def enhanced_stream():
        response_buffer = []
        for chunk in answer_stream:
            # Clean each chunk individually
            cleaned_chunk = clean_response(chunk)
            final_chunk = handle_edge_cases(cleaned_chunk)
            
            # Additional check for empty chunks
            if final_chunk.strip():
                response_buffer.append(final_chunk)
                yield final_chunk
                
        # Final cleanup of aggregated response
        full_response = clean_response("".join(response_buffer))
        final_response = handle_edge_cases(full_response)
        
        # Update conversation history with only last 2 exchanges
        user_session.conversation_history.extend([
            {"role": "user", "content": query},
            {"role": "assistant", "content": final_response}
        ])
        
        # Update conversation history with cleaned version
        # Keep only last 4 messages (2 full exchanges)
        user_session.conversation_history = user_session.conversation_history[-4:]
        save_user_session(user_session)

    return Response(enhanced_stream())
