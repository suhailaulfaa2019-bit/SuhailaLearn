"""SuhailaLearn - Chat Routes"""

from flask import Blueprint, request, jsonify, session
import uuid
from gemini_service import answer_question
from storage import save_chat_message, get_chat_history, clear_chat_history, update_user_stats, get_or_create_user

chat_bp = Blueprint('chat', __name__)


def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        get_or_create_user(session['session_id'])
    return session['session_id']


@chat_bp.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        question = data.get('question', '').strip()
        subject = data.get('subject', '')
        session_id = get_session_id()

        if not question:
            return jsonify({"error": "Pertanyaan tidak boleh kosong"}), 400

        # Get chat history for context
        history = get_chat_history(session_id, limit=10)

        # Save user message
        save_chat_message(session_id, "user", question, subject)
        update_user_stats(session_id, "total_questions_asked")

        # Get AI answer
        answer = answer_question(question, subject, history)

        # Save AI response
        save_chat_message(session_id, "assistant", answer, subject)

        return jsonify({
            "success": True,
            "answer": answer,
            "session_id": session_id
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@chat_bp.route('/api/chat/history', methods=['GET'])
def get_history():
    session_id = get_session_id()
    history = get_chat_history(session_id, limit=50)
    return jsonify({"history": history})


@chat_bp.route('/api/chat/clear', methods=['POST'])
def clear_history():
    session_id = get_session_id()
    clear_chat_history(session_id)
    return jsonify({"success": True, "message": "Riwayat chat berhasil dihapus"})
