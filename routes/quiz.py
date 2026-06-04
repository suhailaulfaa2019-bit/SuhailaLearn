"""SuhailaLearn - Quiz Routes"""

from flask import Blueprint, request, jsonify, session
import uuid
from gemini_service import generate_quiz
from storage import save_quiz_result, get_quiz_results, get_quiz_analytics, get_or_create_user

quiz_bp = Blueprint('quiz', __name__)


def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        get_or_create_user(session['session_id'])
    return session['session_id']


@quiz_bp.route('/api/quiz/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        subject = data.get('subject', '').strip()
        topic = data.get('topic', '').strip()
        num_questions = int(data.get('num_questions', 5))
        difficulty = data.get('difficulty', 'medium')

        if not subject or not topic:
            return jsonify({"error": "Mata pelajaran dan topik harus diisi"}), 400

        num_questions = min(max(num_questions, 3), 10)
        quiz_data = generate_quiz(subject, topic, num_questions, difficulty)

        return jsonify({"success": True, "quiz": quiz_data})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@quiz_bp.route('/api/quiz/submit', methods=['POST'])
def submit():
    try:
        data = request.json
        session_id = get_session_id()
        subject = data.get('subject', '')
        questions = data.get('questions', [])
        user_answers = data.get('user_answers', {})

        score = 0
        results = []
        for q in questions:
            q_id = str(q['id'])
            user_ans = user_answers.get(q_id, '')
            correct = q['correct_answer']
            is_correct = user_ans == correct
            if is_correct:
                score += 1
            results.append({
                "id": q['id'],
                "question": q['question'],
                "user_answer": user_ans,
                "correct_answer": correct,
                "is_correct": is_correct,
                "explanation": q.get('explanation', '')
            })

        total = len(questions)
        result_id = save_quiz_result(session_id, subject, score, total, results)
        percentage = round((score / total) * 100, 1) if total > 0 else 0

        feedback = "Luar biasa! Penguasaan materi sangat baik!" if percentage >= 80 else \
                   "Bagus! Terus tingkatkan belajarmu!" if percentage >= 60 else \
                   "Perlu lebih banyak latihan. Jangan menyerah!"

        return jsonify({
            "success": True,
            "result_id": result_id,
            "score": score,
            "total": total,
            "percentage": percentage,
            "feedback": feedback,
            "details": results
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@quiz_bp.route('/api/quiz/history', methods=['GET'])
def history():
    session_id = get_session_id()
    results = get_quiz_results(session_id)
    return jsonify({"results": results})


@quiz_bp.route('/api/quiz/analytics', methods=['GET'])
def analytics():
    session_id = get_session_id()
    data = get_quiz_analytics(session_id)
    return jsonify(data)
